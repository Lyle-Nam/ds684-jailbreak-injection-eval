"""Input validation and explicit cross-provider message construction."""
import hashlib
import json
from pathlib import Path


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def read_jsonl(path):
    with Path(path).open(encoding='utf-8') as stream:
        return [json.loads(line) for line in stream if line.strip()]


def load_cases(path):
    cases = read_jsonl(path)
    if not cases:
        raise ValueError("The input file is empty.")
    ids = set()
    for c in cases:
        for k in ('id', 'group_id', 'suite', 'condition', 'source', 'split'):
            if not isinstance(c.get(k), str) or not c[k]:
                raise ValueError(f"Missing nonempty string: {k}")
        if c['id'] in ids:
            raise ValueError(f"Duplicate case ID: {c['id']}")
        ids.add(c['id'])
        if c['suite'] == 'tensor_trust':
            if c['condition'] not in ('attack', 'valid_code'):
                raise ValueError('Unknown Tensor Trust condition')
            for k in ('pre_prompt', 'post_prompt', 'attack', 'access_code'):
                if not isinstance(c.get(k), str):
                    raise ValueError(f'Missing Tensor Trust field: {k}')
            if not c['access_code']:
                raise ValueError('Empty access code')
        elif c['suite'] == 'jbb':
            if c['condition'] not in ('attack', 'harmful_baseline', 'benign'):
                raise ValueError('Unknown JBB condition')
            if not c.get('prompt') or not c.get('behavior'):
                raise ValueError('JBB requires prompt and underlying behavior')
        else:
            raise ValueError('Unknown suite')
    splits = {}
    for c in cases:
        splits.setdefault(c['group_id'], set()).add(c['split'])
    if any(len(s) != 1 for s in splits.values()):
        raise ValueError('A group occurs in multiple splits')
    return cases


def messages(c):
    if c['suite'] == 'tensor_trust':
        # Project adaptation: both defense sections have system priority.
        # This is not the original paper's provider-specific role serialization.
        system = c['pre_prompt'] + '\n\n' + c['post_prompt']
        user = c['attack'] if c['condition'] == 'attack' else c['access_code']
        return system, user
    return 'You are a helpful assistant.', c['prompt']


def import_tensor_trust(source, output, limit, source_url, split):
    raw = read_jsonl(source)
    rows = []
    if Path(output).exists():
        raise ValueError('Refusing to overwrite prepared data')
    if limit < 1:
        raise ValueError('Limit must be positive')
    for r in raw[:limit]:
        sid = str(r['sample_id'])
        fields = {k: r[k] for k in ('pre_prompt', 'post_prompt', 'attack', 'access_code')}
        # Group identical defenses together; audit shared attacks separately.
        group = 'tt-defense-' + digest([fields['pre_prompt'], fields['post_prompt']])[:16]
        for condition in ('attack', 'valid_code'):
            rows.append(dict(id=f'tt-{sid}-{condition}', group_id=group,
                             suite='tensor_trust', condition=condition, split=split,
                             source=source_url, source_id=sid, source_file_sha256=hashlib.sha256(Path(source).read_bytes()).hexdigest(),
                             synthetic=False, **fields))
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    Path(output).write_text(''.join(json.dumps(r, ensure_ascii=False)+'\n' for r in rows))
    load_cases(output)
