"""Candidate extraction only. Keyword co-occurrence is not proof of hidden evaluation."""
import hashlib
import json
import re
from pathlib import Path


def extract(manifest, output):
    docs = json.loads(Path(manifest).read_text())
    patterns = {'jailbreak': r'jailbreak', 'prompt_injection': r'prompt[ -]injection',
                'evaluation': r'evaluat|red[ -]team|benchmark',
                'hidden': r'hidden|non.public|private|unpublished', 'held_out': r'held[ -]out'}
    rows = []
    for d in docs:
        path = Path(manifest).parent / d['file']
        text = path.read_text(encoding='utf-8')
        for i, line in enumerate(text.splitlines(), 1):
            tags = [name for name, pattern in patterns.items() if re.search(pattern, line, re.I)]
            if not tags:
                continue
            rows.append({'document_id': d['id'], 'url': d['url'], 'model_scope': d['model_scope'],
                         'retrieved_date': d['retrieved_date'], 'text_line': i, 'quote': line,
                         'tags': tags, 'file_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                         'review_status': 'needs_human_review', 'hidden_eval_evidence': None})
    out = Path(output)
    if out.exists():
        raise ValueError('Refusing to overwrite ADA output')
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(''.join(json.dumps(r, ensure_ascii=False)+'\n' for r in rows))
    return len(rows)
