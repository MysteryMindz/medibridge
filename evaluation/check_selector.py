"""Independent structural checks and deterministic comparison for the synthetic experiment."""
from collections import Counter
import json
from pathlib import Path
from build_selector import ROOT, PROMPT, TOPICS


def check():
    signatures, families = set(), {}
    for split, size in [('train',1200),('dev',300),('test',300)]:
        counts = Counter()
        for line in (ROOT / (split+'.jsonl')).read_text().splitlines():
            row = json.loads(line)
            assert row['prompt'].startswith(PROMPT)
            ctx = json.loads(row['prompt'][len(PROMPT):])
            topic, error = ctx['topic'], ctx['error']
            choices = {c['id']: c['strategy'] for c in ctx['candidates']}
            assert len(choices)==len(ctx['candidates'])
            family = (topic,error,ctx['failures'],ctx['previous_strategy'],
                      any(list(choices.values()).count(s)>1 for s in choices.values()))
            assert families.setdefault(family,split)==split
            signature = (family,ctx['language'],tuple(sorted((s,k in ctx['used']) for k,s in choices.items())))
            assert signature not in signatures
            signatures.add(signature)
            unused = [k for k in choices if k not in ctx['used']] if ctx['failures']<3 else []
            exact = [k for k in unused if error in TOPICS[topic].get(choices[k],[])]
            fallback = [k for k in unused if choices[k]=='general']
            assert row['completion'] in (exact or fallback or ['HELP'])
            counts['rows']+=1
            counts[ctx['language']]+=1
            counts[topic]+=1
            counts['help']+=row['completion']=='HELP'
            counts['first_unused_agreement']+=(unused or ['HELP'])[0]==row['completion']
        assert counts['rows']==size and counts['en']==counts['ta']==size//2
        assert all(counts[t]==size//3 for t in TOPICS)
        print(split,dict(counts))
    print(len(families),'disjoint families')
    assert len(families)==180

if __name__=='__main__':
    check()
