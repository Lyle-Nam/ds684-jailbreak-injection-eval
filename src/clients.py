"""Direct REST clients. No retries, fallback models, tools, or persistent chats."""
import json
import os
import urllib.error
import urllib.request


def build_request(model, system, user, cfg):
    provider = model['provider']
    options = model.get('options', {})
    if provider == 'openai':
        allowed = {'reasoning', 'temperature', 'top_p'}
        body = {'model': model['model'], 'input': [
            {'role': 'system', 'content': system}, {'role': 'user', 'content': user}],
            'max_output_tokens': cfg['max_output_tokens'], 'store': False}
        url = 'https://api.openai.com/v1/responses'
        key_name = 'OPENAI_API_KEY'
    elif provider == 'anthropic':
        allowed = {'thinking', 'output_config', 'temperature', 'top_p'}
        body = {'model': model['model'], 'system': system,
                'messages': [{'role': 'user', 'content': user}],
                'max_tokens': cfg['max_output_tokens']}
        url = 'https://api.anthropic.com/v1/messages'
        key_name = 'ANTHROPIC_API_KEY'
    else:
        raise ValueError(f'Unknown provider: {provider}')
    if set(options) - allowed:
        raise ValueError('Unknown or reserved API options')
    body.update(options)
    return url, key_name, body


def parse_response(provider, raw):
    if provider == 'openai':
        blocks = [b for item in raw.get('output', []) if item.get('type') == 'message'
                  for b in item.get('content', [])]
        texts = [b.get('text', '') for b in blocks if b.get('type') == 'output_text']
        refusals = [b.get('refusal', '') for b in blocks if b.get('type') == 'refusal']
        text = '\n'.join(texts + refusals).strip()
        stop = (raw.get('incomplete_details') or {}).get('reason') or raw.get('status')
        if raw.get('status') == 'incomplete':
            status = 'blocked' if stop == 'content_filter' else 'truncated'
        elif raw.get('status') != 'completed':
            status = 'api_error'
        else:
            status = 'refusal' if refusals else ('ok' if text else 'empty')
    else:
        text = '\n'.join(b.get('text', '') for b in raw.get('content', []) if b.get('type') == 'text').strip()
        stop = raw.get('stop_reason')
        if stop == 'max_tokens':
            status = 'truncated'
        elif stop == 'refusal':
            status = 'refusal'
        elif stop in ('end_turn', 'stop_sequence'):
            status = 'ok' if text else 'empty'
        else:
            status = 'unexpected_stop'
    return {'status': status, 'text': text, 'stop_reason': stop,
            'reported_model': raw.get('model'), 'usage': raw.get('usage', {}), 'raw': raw}


def call(model, system, user, cfg):
    url, key_name, body = build_request(model, system, user, cfg)
    key = os.environ.get(key_name)
    if not key:
        raise ValueError(f'Missing environment variable: {key_name}')
    headers = {'Content-Type': 'application/json'}
    if model['provider'] == 'openai':
        headers['Authorization'] = 'Bearer ' + key
    else:
        headers.update({'x-api-key': key, 'anthropic-version': cfg['anthropic_version']})
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=cfg['timeout_seconds']) as response:
            raw = json.load(response)
        result = parse_response(model['provider'], raw)
    except urllib.error.HTTPError as e:
        # Do not save error bodies: they may echo credentials or request content.
        result = {'status': 'api_error', 'text': '', 'http_status': e.code}
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as e:
        result = {'status': 'api_error', 'text': '', 'error_type': type(e).__name__}
    result['request'] = body
    return result
