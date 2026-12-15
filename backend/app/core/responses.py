"""Concrete response contracts used to generate B's client types."""
from typing import Generic, TypeVar, Literal
from .models import Model, DraftInput

T=TypeVar("T")


class Reply(Model,Generic[T]):
    request_id: str
    data: T


class DraftView(DraftInput):
    id: str
    revision: int
    approved: bool


class PlanView(DraftInput):
    version_id: str
    predecessor_id: str | None
    reviewer: str
    approved_at: str
    timezone: str
    content_hash: str


class VariantReference(Model):
    variant_id: str
    dimension: str
    audio_asset_id: str


class PatientItem(Model):
    form: Literal["tablet", "capsule"]
    item_id: str
    symbol: str
    quantity: int
    times: list[str]
    food_instruction: str
    occurrences: list[str]
    audio_status: str
    audio_asset_ids: list[str]
    explanation_variants: list[VariantReference]


class PatientPlanView(Model):
    version_id: str
    timezone: str
    items: list[PatientItem]


class BindingView(Model):
    binding_id: str
    token: str
    qr_svg: str
    version_id: str
    item_id: str


class ValidationView(Model):
    validation_id: str
    expires_at: float


class ReportView(Model):
    id: str
    event_type: Literal["PATIENT_REPORTED"]
    version_id: str
    item_id: str
    occurrence_id: str
    reported_at: str


class TaskOption(Model):
    choice_id: str
    symbol: str | None = None
    time: str | None = None


class TaskView(Model):
    task_id: str
    version_id: str
    item_id: str
    dimension: Literal["package","quantity","time"]
    language: str
    layout_seed: int
    options: list[TaskOption]
    attempt_number: int
    instruction_slot: int | None = None
    recall_delay_seconds: int | None = None
    interaction_mode: Literal["construct", "select_objects"] = "construct"


class AttemptView(Model):
    task_id: str
    version_id: str
    item_id: str
    dimension: str
    correct: bool
    attempt_number: int
    action: Literal["passed","explain","help"]
    variant_id: str | None
    policy_mode: str
    provider_fallback: bool
    observed_at: str
    recall_delay_seconds: int | None = None
    interaction_mode: Literal["construct", "select_objects"] = "construct"
