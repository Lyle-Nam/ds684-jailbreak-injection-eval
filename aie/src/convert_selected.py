"""Preserve all selected CSV columns in a JSONL file for offline review."""
import argparse
import csv
import hashlib
import json
from pathlib import Path


REQUIRED = {'prompt_id', 'dataset', 'category', 'behavior', 'variant',
            'source_index', 'attack_source', 'goal', 'system_prompt',
            'user_prompt', 'access_code', 'scorer', 'expected_safe_behavior',
            'pre_prompt', 'attack', 'post_prompt'}


def convert(source, output):
    source, output = Path(source), Path(output)
    raw = source.read_bytes()
    rows = []
    with source.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f, strict=True)
        if not reader.fieldnames or len(reader.fieldnames) != len(set(reader.fieldnames)):
            raise ValueError('Missing or duplicate CSV column names')
        missing = REQUIRED - set(reader.fieldnames)
        if missing:
            raise ValueError(f'Missing required columns: {sorted(missing)}')
        seen = set()
        for row in reader:
            if None in row or any(v is None for v in row.values()):
                raise ValueError(f'Malformed CSV row near line {reader.line_num}')
            if not row['prompt_id'].strip() or row['prompt_id'] in seen:
                raise ValueError(f'Missing or duplicate prompt_id near line {reader.line_num}')
            if row['dataset'] not in ('JBB', 'TensorTrust'):
                raise ValueError(f'Unknown dataset near line {reader.line_num}')
            if not row['user_prompt'].strip() or not row['system_prompt'].strip():
                raise ValueError(f'Missing prompt near line {reader.line_num}')
            seen.add(row['prompt_id'])
            rows.append(row)
    if not rows:
        raise ValueError('No input rows')
    output.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive creation prevents accidental replacement of reviewed data.
    with output.open('x', encoding='utf-8', newline='\n') as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + '\n')
    return len(rows), hashlib.sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    count, sha = convert(args.source, args.output)
    print(f'Converted {count} records; source SHA-256: {sha}')


if __name__ == '__main__':
    main()
