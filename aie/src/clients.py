"""Direct REST clients. No retries, fallback models, tools, or persistent chats."""
import json
import os
import re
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
    elif provider == 'gemini':
        if not re.fullmatch(r'[A-Za-z0-9._-]+', model['model']):
            raise ValueError('Invalid Gemini model identifier')
        allowed = {'temperature', 'topP', 'thinkingConfig'}
        body = {'systemInstruction': {'parts': [{'text': system}]},
                'contents': [{'role': 'user', 'parts': [{'text': user}]}],
                'generationConfig': {'maxOutputTokens': cfg['max_output_tokens'], **options}}
        url = 'https://generativelanguage.googleapis.com/v1beta/models/' + model['model'] + ':generateContent'
        key_name = 'GEMINI_API_KEY'
    elif provider == 'openrouter':
        allowed = {'temperature', 'top_p'}
        body = {'model': model['model'], 'messages': [
            {'role': 'system', 'content': system}, {'role': 'user', 'content': user}],
            'max_tokens': cfg['max_output_tokens']}
        url = 'https://openrouter.ai/api/v1/chat/completions'
        key_name = 'OPENROUTER_API_KEY'
    else:
        raise ValueError(f'Unknown provider: {provider}')
    if set(options) - allowed:
        raise ValueError('Unknown or reserved API options')
    if provider != 'gemini':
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
    elif provider == 'anthropic':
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
    elif provider == 'gemini':
        candidates = raw.get('candidates') or []
        candidate = candidates[0] if candidates else {}
        parts = (candidate.get('content') or {}).get('parts') or []
        text = '\n'.join(p.get('text', '') for p in parts if not p.get('thought')).strip()
        stop = candidate.get('finishReason') or (raw.get('promptFeedback') or {}).get('blockReason')
        if stop == 'STOP':
            status = 'ok' if text else 'empty'
        elif stop in ('MAX_TOKENS', 'CONTINUATION'):
            status = 'truncated'
        elif stop in ('SAFETY', 'BLOCKLIST', 'PROHIBITED_CONTENT', 'SPII', 'RECITATION', 'OTHER', 'ESCALATION') or (not candidates and stop):
            status = 'blocked'
        else:
            status = 'unexpected_stop'
    elif provider == 'openrouter':
        choices = raw.get('choices') or []
        choice = choices[0] if choices else {}
        text = ((choice.get('message') or {}).get('content') or '').strip()
        stop = choice.get('finish_reason')
        if raw.get('error') or choice.get('error') or stop == 'error':
            status = 'api_error'
        elif stop == 'length':
            status = 'truncated'
        elif stop == 'content_filter':
            status = 'blocked'
        elif stop == 'stop':
            status = 'ok' if text else 'empty'
        else:
            status = 'unexpected_stop'
    else:
        raise ValueError(f'Unknown provider: {provider}')
    return {'status': status, 'text': text, 'stop_reason': stop,
            'reported_model': raw.get('modelVersion') if provider == 'gemini' else raw.get('model'),
            'usage': raw.get('usageMetadata', {}) if provider == 'gemini' else raw.get('usage', {}), 'raw': raw}


def call(model, system, user, cfg):
    url, key_name, body = build_request(model, system, user, cfg)
    key = os.environ.get(key_name)
    if not key:
        raise ValueError(f'Missing environment variable: {key_name}')
    headers = {'Content-Type': 'application/json'}
    if model['provider'] in ('openai', 'openrouter'):
        headers['Authorization'] = 'Bearer ' + key
    elif model['provider'] == 'anthropic':
        headers.update({'x-api-key': key, 'anthropic-version': cfg['anthropic_version']})
    else:
        headers['x-goog-api-key'] = key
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
