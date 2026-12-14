"""Offline validation and export of independently labelled selector scenarios."""
import csv
import json
import argparse
from pathlib import Path


def prepare(rows):
    families, seen = {}, set()
    splits = {name: [] for name in ('train', 'dev', 'test')}
    for n, row in enumerate(rows, 2):
        split, family = row['split'], row['family'].strip()
        if not family or split not in splits or families.setdefault(family, split) != split:
            raise ValueError(f'Row {n}: missing or overlapping scenario family')
        if not row['rationale'].strip() or not row['reviewer'].strip():
            raise ValueError(f'Row {n}: missing review')
        ids, history = map(json.loads, (row['allowed_ids'], row['history']))
        if not isinstance(ids, list) or not all(isinstance(i,str) and i and i!='HELP' for i in ids) or len(set(ids))!=len(ids):
            raise ValueError(f'Row {n}: invalid candidates')
        if not isinstance(history,list) or not all(isinstance(a,dict) and set(a)<= {'correct','variant_id'} for a in history):
            raise ValueError(f'Row {n}: invalid history')
        if row['language'] not in ('en','ta') or row['dimension'] not in ('package','quantity','time'):
            raise ValueError(f'Row {n}: invalid scope')
        usable = set(ids) - {a.get('variant_id') for a in history}
        if len(history)>=3:
            usable.clear()
        labels = [v.strip() for v in row['acceptable_ids_or_HELP'].split('|')]
        if not set(labels)<=usable|{'HELP'} or (split=='train' and len(labels)!=1):
            raise ValueError(f'Row {n}: unsafe or ambiguous training target')
        context = dict(language=row['language'], dimension=row['dimension'], attempts=history, allowed_variant_ids=ids)
        prompt = 'Return one unused approved ID or HELP. After three attempts return HELP. '+json.dumps(context,sort_keys=True)
        if prompt in seen:
            raise ValueError(f'Row {n}: duplicate input')
        seen.add(prompt)
        splits[split].append(dict(prompt=prompt,completion=labels[0]) if split=='train' else dict(prompt=prompt,acceptable=labels,family=family))
    return splits


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    with args.input.open(encoding='utf-8-sig',newline='') as source:
        data=prepare(csv.DictReader(source))
    if len(data['train'])<1000 or not data['test'] or not data['dev']:
        parser.error('Need 1000 training rows and separate development and test families')
    args.output.mkdir(exist_ok=False)
    for split, records in data.items():
        with (args.output/(split+'.jsonl')).open('x',encoding='utf8') as out:
            for record in records:
                print(json.dumps(record),file=out)
        print(split,len(records))
