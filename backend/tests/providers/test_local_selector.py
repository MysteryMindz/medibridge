import asyncio
import json
from types import SimpleNamespace
import pytest
from app.core.ports import SelectionContext
from app.providers.local_selector import LocalSelector, observe, PROMPT
from evaluation.build_selector import PROMPT as TRAIN_PROMPT


def test_observations():
    assert observe(SimpleNamespace(quantity=2), {}, {"quantity":1}) == "one_extra"
    assert observe(SimpleNamespace(quantity=0), {}, {"quantity":1}) == "empty_selection"
    options = [{"choice_id":"a","symbol":"square","time":"08:00"},
               {"choice_id":"b","symbol":"circle","time":"20:00"}]
    body = SimpleNamespace(choice_id="a", choice_ids=["a"])
    assert observe(body, {"options":options}, {"choice_id":"b"}) == "square_for_circle"
    assert observe(body, {"options":options}, {"choice_ids":["b"]}) == "morning_for_evening"
    assert observe(body, {"options":options}, {"choice_ids":["a","b"]}) == "missing_slot"


@pytest.mark.parametrize("answer", ["v0", "HELP", "v1", "v0 extra"])
def test_bounded_selector(answer):
    assert PROMPT == TRAIN_PROMPT
    async def predict(prompt):
        assert "private" not in prompt
        row = json.loads(prompt[len(PROMPT):])
        assert row["used"] == ["v1"] and row["previous_strategy"] == "general"
        assert row["failures"] == 2 and row["error"] == "one_short"
        return answer
    ctx = SelectionContext(version_id="private-plan", item_id="private-item", language="en",
        dimension="quantity", error="one_short", allowed_variant_ids=["private-new"],
        clip_hashes={"private-new":"abc","private-used":"def"},
        attempts=[{"correct":False,"variant_id":"private-used"},{"correct":False}])
    registry = {("quantity","en","abc"):"count", ("quantity","en","def"):"general"}
    selector = LocalSelector(predict, registry)
    if answer in ("v0", "HELP"):
        result = asyncio.run(selector.select(ctx))
        assert result.mode == "tuned"
        assert result.variant_id == ("private-new" if answer == "v0" else None)
    else:
        with pytest.raises(ValueError):
            asyncio.run(selector.select(ctx))
    ctx.language = "ta"
    assert asyncio.run(selector.select(ctx)).mode == "rules"


def test_request_export_omits_internal_ids():
    from evaluation.prepare_cues import prepare
    clips = [dict(dimension="quantity", language="en", sha256=h, strategy=s)
             for h,s in [("privatehash","count"),("secondhash","controls")]]
    rows = [("private-item","quantity","en","private-id","privatehash"),
            ("private-item","quantity","en","private-02-retry","secondhash")]
    prompts = asyncio.run(prepare(rows,clips))
    assert len(prompts) == 15
    assert all("private" not in p and "hash" not in p for p in prompts.values())
    assert not asyncio.run(prepare(rows,clips[:1]))


def test_offline_review_rejects_changed_used_and_missing_choices():
    from evaluation.review_cues import accept, index
    import hashlib
    prompt = PROMPT + json.dumps(dict(candidates=[{"id":"v0"},{"id":"v1"}],used=["v1"],failures=2))
    key = hashlib.sha256(prompt.encode()).hexdigest()
    prompts = {key:prompt}
    assert accept(prompts,{key:"v0"},{key:"v0"}) == {key:"v0"}
    for suffix in ("\n","\r\n"):
        assert accept(prompts,{key:"v0"+suffix},{key:"v0"}) == {key:"v0"}
    for invalid in ("v0 extra","v0\n\n"," v0","v0\nHELP","v0 "):
        assert accept(prompts,{key:invalid},{key:"v0"}) == {}
    assert accept(prompts,{key:"v0"},{key:"SKIP"}) == {}
    assert accept(prompts,{key:"HELP"},{key:"HELP"}) == {key:"HELP"}
    for choices in [{}, {key:"v1"}, {key:""}]:
        with pytest.raises(ValueError):
            accept(prompts,{key:"v1"},choices)
    with pytest.raises(ValueError):
        accept({key:prompt+" "},{key:"HELP"},{key:"HELP"})
    with pytest.raises(ValueError):
        index([{"prompt_sha256":key,"output":"HELP"}]*2,"output")
