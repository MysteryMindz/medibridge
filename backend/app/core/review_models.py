from typing import Literal
from pydantic import Field
from .models import Model


class SourceDraft(Model):
    source_id: str


class SourceExtraction(Model):
    expected_revision: int = Field(ge=1)


Language = Literal["ta", "en", "hi", "te", "ml"]


class TaskInput(Model):
    version_id: str
    item_id: str
    dimension: Literal["package", "quantity", "time"]
    language: Language = "ta"


class AttemptInput(Model):
    task_id: str
    quantity: int | None = Field(default=None, ge=0, le=12, strict=True)
    choice_id: str | None = None
    choice_ids: list[str] | None = Field(default=None, max_length=24)


class VariantInput(TaskInput):
    variant_id: str = Field(pattern=r"^[a-zA-Z0-9_-]{1,80}$")
    script: str = Field(min_length=1, max_length=2000)
    visual_asset_ids: list[str] = Field(default_factory=list, max_length=10)
    audio_asset_id: str
    confirmed: bool


class HelpInput(Model):
    version_id: str
    item_id: str | None = None
    reason: Literal["comprehension", "audio", "scanner", "plan_changed", "other"]


class ResolveHelp(Model):
    confirmed: bool
    note: str = Field(min_length=1, max_length=500)
