"""Deterministic baseline: only choose from the caller's reviewed whitelist."""
from ..core.ports import SelectionContext, SelectionDecision


class RulesSelector:
    async def select(self, context: SelectionContext) -> SelectionDecision:
        # A supplies scoped approved candidates and owns correctness/retry limits.
        if len(context.attempts) >= 3:
            return SelectionDecision()
        used = {a.get("variant_id") for a in context.attempts}
        for candidate in context.allowed_variant_ids:
            if candidate and candidate not in used:
                return SelectionDecision(variant_id=candidate, mode="rules")
        return SelectionDecision()
