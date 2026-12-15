"""Bounded local inference port. No task identifiers or raw patient inputs in prompts."""
import json
from .rules import RulesSelector
from ..core.ports import SelectionDecision

PROMPT = ("For this fictional practice error return only one candidate ID or HELP. "
          "Use a different approved explanation matching the observed error, otherwise a general cue. "
          "Never repeat a used ID. Return HELP if none fits or after three failed attempts. ")


def observe(body, public, expected):
    if "quantity" in expected:
        delta = body.quantity - expected["quantity"]
        if body.quantity == 0:
            return "empty_selection"
        return ("one_" if abs(delta) == 1 else "several_") + ("extra" if delta > 0 else "short")
    if "choice_id" in expected:
        symbols = {v["choice_id"]: v["symbol"] for v in public["options"]}
        return symbols[body.choice_id] + "_for_" + symbols[expected["choice_id"]]
    slots = {v["choice_id"]: v["time"] for v in public["options"]}
    actual = {slots[i] for i in body.choice_ids}
    target = {slots[i] for i in expected["choice_ids"]}
    if actual < target:
        return "missing_slot"
    if target < actual:
        return "extra_slot"
    if actual == {"08:00"} and target == {"20:00"}:
        return "morning_for_evening"
    if actual == {"20:00"} and target == {"08:00"}:
        return "evening_for_morning"
    return None


class LocalSelector:
    """Inject only after offline evaluation. Registry keys bind strategy to reviewed audio."""
    def __init__(self, predict, registry):
        self.predict = predict
        self.registry = registry

    async def select(self, context):
        used = [a["variant_id"] for a in context.attempts if a.get("variant_id")]
        failures = sum(a.get("correct") is False for a in context.attempts)
        ids = list(dict.fromkeys(context.allowed_variant_ids + used))
        if len(context.attempts) >= 3 or not context.allowed_variant_ids:
            return SelectionDecision()
        if (context.language not in ("en", "ta") or not context.error or
                failures != len(context.attempts) or len(ids) > 4 or not failures):
            return await RulesSelector().select(context)
        aliases = {f"v{i}": value for i, value in enumerate(ids)}
        options = []
        for alias, value in aliases.items():
            strategy = self.registry.get((context.dimension, context.language, context.clip_hashes.get(value)))
            if not strategy:
                return await RulesSelector().select(context)
            options.append({"id": alias, "strategy": strategy})
        request = dict(topic=context.dimension, language=context.language, error=context.error,
                       failures=failures, candidates=options,
                       previous_strategy=options[-1]["strategy"] if used else None,
                       used=[alias for alias, value in aliases.items() if value in used])
        answer = await self.predict(PROMPT + json.dumps(request, sort_keys=True, separators=(",", ":")))
        if answer == "HELP":
            return SelectionDecision(mode="tuned")
        if answer not in aliases or aliases[answer] in used:
            raise ValueError("Invalid model response")
        return SelectionDecision(variant_id=aliases[answer], mode="tuned")

def reviewed_cache(path):
    """Read only offline, human-checked cue decisions. An exact miss falls back."""
    import hashlib
    from pathlib import Path
    from typing import Literal
    from pydantic import Field, StrictBool
    from ..core.models import Model

    class Clip(Model):
        dimension: Literal["quantity", "package", "time"]
        language: Literal["en", "ta"]
        sha256: str = Field(pattern="^[a-f0-9]{64}$")
        strategy: Literal["count","controls","group","outline","corners","locate",
                          "daypart","hands","sequence","general"]

    class Reviewed(Model):
        adapter_sha256: str = Field(pattern="^[a-f0-9]{64}$")
        reviewed: StrictBool
        clips: list[Clip] = Field(min_length=1)
        answers: dict[str, str] = Field(min_length=1)

    data = Reviewed.model_validate_json(Path(path).read_bytes())
    if not data.reviewed:
        raise ValueError("Pending review")
    registry = {(c.dimension,c.language,c.sha256):c.strategy for c in data.clips}
    if len(registry) != len(data.clips):
        raise ValueError("Duplicate reviewed clip")

    async def lookup(prompt):
        return data.answers[hashlib.sha256(prompt.encode()).hexdigest()]

    selector = LocalSelector(lookup, registry)
    selector.status = "reviewed_tuned_cache"
    return selector
