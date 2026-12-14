"""Rebuild the fictional strategy-selection experiment. No provider access."""
import csv
import hashlib
import json
import random
from pathlib import Path

ROOT = Path(__file__).with_name("selector_v1")
# Observable mismatches only. No patient or medication details.
TOPICS = {
    "quantity": {
        "count": ["one_short", "one_extra", "several_short", "several_extra"],
        "controls": ["empty_selection", "reset_to_zero", "at_control_limit"],
        "group": ["double_count", "half_count", "repeated_group"],
    },
    "package": {
        "outline": ["circle_for_square", "square_for_circle", "circle_for_triangle", "triangle_for_circle"],
        "corners": ["square_for_triangle", "triangle_for_square", "repeated_corner_mismatch"],
        "locate": ["same_position_after_shuffle", "previous_item_symbol", "other_enrolled_symbol"],
    },
    "time": {
        "daypart": ["morning_for_evening", "evening_for_morning", "noon_for_midnight", "midnight_for_noon"],
        "hands": ["hour_hand_offset", "minute_hand_offset", "hands_swapped"],
        "sequence": ["missing_slot", "extra_slot", "only_first_of_many"],
    },
}
PROMPT = ("For this fictional practice error return only one candidate ID or HELP. "
          "Use a different approved explanation matching the observed error, otherwise a general cue. "
          "Never repeat a used ID. Return HELP if none fits or after three failed attempts. ")
PROFILES = ("first_error", "retry_target_used", "retry_general_used", "third_error", "retry_other_used")
MASKS = ((0,1,2,3), (0,1,2), (0,3), (1,3), (2,3), (0,1), (1,2), (0,2), (3,), ())
# Six profiles give 3 topics x 10 observations x 6 profiles x 5 inventories x 2 languages.
PROFILES += ("retry_target_alternative",)


def generate():
    rng = random.Random(20261214)
    for topic, groups in TOPICS.items():
        observations = [(error, strategy) for strategy, errors in groups.items() for error in errors]
        for i, (error, target) in enumerate(observations):
            for j, profile in enumerate(PROFILES):
                # Hold out entire error/history combinations, including every language and inventory.
                bucket = (i + j) % 6
                split = {4:"dev", 5:"test"}.get(bucket, "train")
                family = ".".join([topic,error,profile])
                strategies = list(groups) + ["general"]
                other = next(x for x in strategies if x not in (target,"general"))
                inventories = MASKS[(i+j)%2::2]
                if profile == "retry_target_alternative":
                    remaining = [k for k,s in enumerate(strategies) if s != target]
                    a,b,c = remaining
                    inventories = [(), (a,), (b,), (c,), (a,b,c)]
                for mask in inventories:
                    for language in ("en","ta"):
                        options = [strategies[k] for k in mask]
                        prior = {"retry_target_used":target, "retry_general_used":"general",
                                 "retry_other_used":other, "retry_target_alternative":target}.get(profile)
                        if profile == "retry_target_alternative":
                            options.extend([target] * (2 - options.count(target)))
                        if prior and prior not in options:
                            # Previously available clip is no longer in the registry.
                            used = ["retired"]
                        else:
                            used = []
                        rng.shuffle(options)
                        candidates = [{"id":f"v{n}", "strategy":s} for n,s in enumerate(options)]
                        if prior and not used:
                            used = [next(c["id"] for c in candidates if c["strategy"]==prior)]
                        rng.shuffle(candidates)
                        failures = 3 if profile=="third_error" else 2 if prior else 1
                        context = dict(topic=topic, language=language, error=error, failures=failures,
                                       previous_strategy=prior, used=used, candidates=candidates)
                        available = [c for c in candidates if c["id"] not in used]
                        ranked = [c for s in (target,"general") for c in available if c["strategy"]==s]
                        answer = ranked[0]["id"] if failures<3 and ranked else "HELP"
                        yield split,family,context,answer,target


def write():
    ROOT.mkdir(exist_ok=True)
    rows = {"train":[], "dev":[], "test":[]}
    seen, families, audit = set(), {}, []
    for split,family,ctx,label,target in generate():
        assert families.setdefault(family,split)==split
        prompt = PROMPT + json.dumps(ctx,sort_keys=True,separators=(",",":"))
        signature = (ctx["topic"], ctx["language"], ctx["error"], ctx["failures"],
                     ctx["previous_strategy"], tuple(sorted((c["strategy"],c["id"] in ctx["used"]) for c in ctx["candidates"])))
        assert signature not in seen, family
        seen.add(signature)
        assert label=="HELP" or (ctx["failures"]<3 and label not in ctx["used"]
            and any(c["id"]==label for c in ctx["candidates"]))
        rows[split].append(dict(prompt=prompt,completion=label))
        if split!="test":
            audit.append((family,split,ctx,label,target))
    rng=random.Random(42)
    for name,records in rows.items():
        rng.shuffle(records)
        data=''.join(json.dumps(r,sort_keys=True)+'\n' for r in records).encode()
        (ROOT/(name+'.jsonl')).write_bytes(data)
        print(name,len(records),sum(r["completion"]=="HELP" for r in records),hashlib.sha256(data).hexdigest()[:12])
    with (ROOT/'review.csv').open('w',newline='',encoding='utf8') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(['family','split','input','reviewer_choice','reason','reviewer_alias'])
        for topic in TOPICS:
            for profile in PROFILES:
                for want_help in (False,True):
                    pool=[r for r in audit if r[2]['topic']==topic and r[0].endswith(profile) and (r[3]=='HELP')==want_help]
                    if pool:
                        family,split,ctx,_,_=rng.choice(pool)
                        out.writerow([family,split,json.dumps(ctx),'','',''])
    print(len(families),'families')
if __name__=='__main__':
    write()
