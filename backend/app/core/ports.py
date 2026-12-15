"""Stable extension points owned by A; C supplies implementations."""
from typing import Protocol
from pydantic import Field
from .models import Model, Item
from typing import Literal


class ExtractionResult(Model):
    items: list[Item] = Field(min_length=1, max_length=10)
    unresolved_flags: list[str] = Field(default_factory=list)


class SelectionContext(Model):
    version_id: str
    item_id: str
    dimension: Literal["package", "quantity", "time"]
    language: str = "ta"
    attempts: list[dict] = Field(default_factory=list)
    allowed_variant_ids: list[str]
    error: str | None = None
    clip_hashes: dict[str, str] = Field(default_factory=dict)


class SelectionDecision(Model):
    variant_id: str | None = None
    mode: Literal["rules", "base", "tuned"] = "rules"


class PrescriptionExtractor(Protocol):
    async def extract(self, image: bytes, mime_type: str) -> ExtractionResult: ...


class StrategySelector(Protocol):
    async def select(self, context: SelectionContext) -> SelectionDecision: ...
