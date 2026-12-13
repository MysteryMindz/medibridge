"""Canonical contracts. Nullable draft fields never imply clinical defaults."""
from datetime import date
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Item(Model):
    item_id: str = Field(min_length=1, max_length=80)
    medicine: str | None = None
    form: str | None = None
    quantity: int | None = Field(default=None, ge=1, le=12, strict=True)
    unit: str | None = None
    times: list[str] = Field(default_factory=list)
    start_date: date | None = None
    end_date: date | None = None
    food_instruction: Literal["before", "after", "with", "not_applicable"] | None = None
    symbol: Literal["circle", "triangle", "square"] = "circle"
    evidence: str = ""


class DraftInput(Model):
    patient_id: str = Field(min_length=1, max_length=80)
    source_reference: str = Field(min_length=1, max_length=2000)
    items: list[Item] = Field(min_length=1, max_length=10)
    unresolved_flags: list[str] = Field(default_factory=list)


class DraftPatch(DraftInput):
    expected_revision: int = Field(ge=1)


class Approval(Model):
    expected_revision: int = Field(ge=1)
    expected_current_version: str | None = None
    confirmed: bool


class Enrollment(Model):
    version_id: str
    item_id: str


class Validation(Enrollment):
    token: str = Field(min_length=1, max_length=256)
    occurrence_id: str


class ReportInput(Enrollment):
    validation_id: str
    occurrence_id: str


class Revoke(Model):
    reason: str = Field(min_length=1, max_length=300)


class Envelope(Model):
    request_id: str
    data: dict


class ErrorEnvelope(Model):
    request_id: str
    code: str
    details: list[str] = Field(default_factory=list)
