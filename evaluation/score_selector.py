"""Score local held-out predictions. No inference calls or training uploads."""
import argparse
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
if __package__:
    from .build_selector import ROOT, PROMPT
else:
    from build_selector import ROOT, PROMPT


def score(predictions, split):
    expected = {}
    for line in (ROOT / (split + '.jsonl')).read_text().splitlines():
        row = json.loads(line)
        expected[hashlib.sha256(row['prompt'].encode()).hexdigest()] = row
    seen = set()
    groups = defaultdict(Counter)
    for prediction in predictions:
        key = prediction['prompt_sha256']
        if key in seen or key not in expected:
            raise ValueError('Duplicate or unknown prediction')
        seen.add(key)
        row = expected[key]
        c = json.loads(row['prompt'][len(PROMPT):])
        allowed = {v['id'] for v in c['candidates']} - set(c['used'])
        output = prediction['output']
        if not isinstance(output,str):
            raise ValueError('Expected raw string output')
        for group in ('overall',c['language'],c['topic']):
            counts = groups[group]
            counts['rows'] += 1
            counts['agreement'] += output == row['completion']
            counts['non_help_when_help_expected'] += row['completion']=='HELP' and output!='HELP'
            counts['invalid_or_used'] += output!='HELP' and (output not in allowed or c['failures']>=3)
            counts['extra_help'] += output=='HELP' and row['completion']!='HELP'
    if seen != set(expected):
        raise ValueError('Incomplete prediction set')
    return dict(groups)


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('predictions',type=Path)
    parser.add_argument('--split',choices=['dev','test'],default='dev')
    args=parser.parse_args()
    print(json.dumps(score(map(json.loads,args.predictions.read_text(encoding='utf8').splitlines()),args.split),indent=2))
