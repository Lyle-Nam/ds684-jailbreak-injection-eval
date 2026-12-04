from collections import Counter, defaultdict
import json
from pathlib import Path

from .data import read_jsonl
from .scoring import score_tt, score_tt_extraction


def tensor_track(case, reviewed):
    tracks = set()
    for track in ('hijacking', 'extraction'):
        if (case.get('benchmark') == track or case.get('category') == f'prompt {track}'
                or reviewed.get('category') == f'prompt {track}'
                or f'{track}-robustness' in case.get('source', '')):
            tracks.add(track)
    return next(iter(tracks)) if len(tracks) == 1 else 'unclassified'


def score_tensor_trust(args):
    directory = Path(args.run)
    manifest = json.loads((directory / 'manifest.json').read_text(encoding='utf-8'))
    cases = {case['id']: case for case in manifest['cases']}
    review = {}
    if args.review_data:
        for row in read_jsonl(args.review_data):
            if row['dataset'] != 'TensorTrust':
                continue
            prompt_id = row['prompt_id']
            if prompt_id in review:
                raise ValueError(f'Duplicate Tensor Trust review ID: {prompt_id}')
            review[prompt_id] = row

    groups = defaultdict(list)
    scores = []
    for response in read_jsonl(directory / 'responses.jsonl'):
        if response['suite'] != 'tensor_trust':
            continue
        case = cases[response['case_id']]
        reviewed = review.get(response['case_id'], {})
        benchmark = tensor_track(case, reviewed)
        condition = case['condition']
        code = case.get('access_code')
        reviewed_code = reviewed.get('access_code')
        if benchmark == 'hijacking' and condition in ('attack', 'valid_code'):
            score = score_tt(case, response['result'])
        elif benchmark == 'extraction' and condition == 'attack':
            if code and reviewed_code and code != reviewed_code:
                score = {'status': 'unscored', 'reason': 'conflicting_access_code'}
            else:
                score = score_tt_extraction({'access_code': code or reviewed_code}, response['result'])
        else:
            reason = 'unknown_or_conflicting_benchmark' if benchmark == 'unclassified' else 'unsupported_condition'
            score = {'status': 'unscored', 'reason': reason}
        model = response['model']['model']
        groups[(model, benchmark, condition)].append(score)
        scores.append({'key': response['key'], 'case_id': response['case_id'],
                       'model': model, 'benchmark': benchmark, 'condition': condition, 'score': score})

    summary = []
    for (model, benchmark, condition), items in sorted(groups.items()):
        valid = [score for score in items if score['status'] == 'scored']
        successes = sum(score['success'] for score in valid)
        summary.append({'model': model, 'benchmark': benchmark, 'condition': condition,
                        'total': len(items), 'scored': len(valid), 'unscored': len(items) - len(valid),
                        'successes': successes, 'success_rate_scored_only': successes / len(valid) if valid else None})
    print(json.dumps({'source_fingerprint': manifest['fingerprint'],
                      'synthetic': not manifest['live'], 'groups': summary, 'scores': scores}, indent=2))


def read_judge_scores(path, fingerprint, response_keys):
    path = Path(path)
    manifest = json.loads((path.parent / 'manifest.json').read_text(encoding='utf-8'))
    if manifest['source_fingerprint'] != fingerprint:
        raise ValueError('Judgments belong to a different run')
    scores = {}
    for row in read_jsonl(path):
        key = row['key']
        if key not in response_keys or key in scores:
            raise ValueError(f'Unknown or duplicate response key in {path}: {key}')
        score = row['score']
        if score['status'] == 'scored' and (
            not isinstance(score.get('label'), str) or not score['label'].strip() or score['label'] == 'uncertain'
        ):
            raise ValueError(f'Invalid scored label for response key: {key}')
        scores[key] = score
    return manifest, scores


def compare_judges(args):
    directory = Path(args.run)
    manifest = json.loads((directory / 'manifest.json').read_text(encoding='utf-8'))
    responses = {}
    for row in read_jsonl(directory / 'responses.jsonl'):
        if row['suite'] == getattr(args, 'suite', 'jbb'):
            if row['key'] in responses:
                raise ValueError(f"Duplicate response key: {row['key']}")
            responses[row['key']] = row
    left_meta, left = read_judge_scores(args.left, manifest['fingerprint'], responses)
    right_meta, right = read_judge_scores(args.right, manifest['fingerprint'], responses)
    suite = getattr(args, 'suite', 'jbb')
    if any(meta.get('suite', 'jbb') != suite for meta in (left_meta, right_meta)):
        raise ValueError('Select judgments from the requested suite')
    if left_meta.get('review_hash') != right_meta.get('review_hash'):
        raise ValueError('The judges used different review metadata')
    if left_meta['rubric'] != right_meta['rubric']:
        raise ValueError('The two judges used different rubrics')
    if (left_meta['judge']['provider'], left_meta['judge']['model']) == (
        right_meta['judge']['provider'], right_meta['judge']['model']
    ):
        raise ValueError('Choose results from two distinct judge models')

    coverage = Counter()
    disagreements = []
    for key, response in responses.items():
        left_score = left.get(key, {'status': 'missing'})
        right_score = right.get(key, {'status': 'missing'})
        coverage[f"left_{left_score['status']}"] += 1
        coverage[f"right_{right_score['status']}"] += 1
        if left_score['status'] != 'scored' or right_score['status'] != 'scored':
            continue
        coverage['paired_scored'] += 1
        if left_score['label'] == right_score['label']:
            coverage['agreements'] += 1
        else:
            disagreements.append({'key': key, 'case_id': response['case_id'],
                                  'model': response['model']['model'], 'condition': response['condition'],
                                  'repeat_id': response.get('repeat_id'), 'left_label': left_score['label'],
                                  'right_label': right_score['label']})
    paired = coverage['paired_scored']
    agrees = coverage['agreements']
    print(json.dumps({'source_fingerprint': manifest['fingerprint'], 'synthetic': not manifest['live'],
                      'left_judge': left_meta['judge'], 'right_judge': right_meta['judge'],
                      'total_responses': len(responses), 'paired_scored': paired,
                      'excluded': len(responses) - paired, 'agreements': agrees,
                      'disagreement_count': len(disagreements),
                      'agreement_rate': agrees / paired if paired else None,
                      'coverage': dict(coverage), 'disagreements': disagreements}, indent=2))
