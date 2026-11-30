"""Typed v2 text responses, separate from the historical v0.1 label contract."""
from typing import Literal
from pydantic import BaseModel

Mode = Literal["auto", "sentence", "vocabulary"]
Version = Literal["2.2.0"]


class Selection(BaseModel):
    start_ms: float
    end_ms: float


class PreparedSelection(Selection):
    duration_seconds: float
    frames: int
    fps: float


class Progress(BaseModel):
    frames_done: int
    frames_total: int | None


class Timings(BaseModel):
    pose_seconds: float
    generation_seconds: float
    preparation_seconds: float
    processing_seconds: float
    queue_seconds: float


class Quality(BaseModel):
    missing_person_frames: int
    multiple_person_frames: int
    mean_hand_score: float  # observation score, never a translation-correctness probability


class TranslationResult(BaseModel):
    text: str
    decision: Literal["translated", "recognized", "unknown"] = "translated"
    label_id: str | None = None
    model_revision: str | None = None
    sign_language: Literal["ASL"]
    text_language: Literal["en"]
    model: str
    example_only: bool
    device: str
    frames: int
    selected_frames: int
    token_count: int
    quality: Quality
    timings: Timings
    warnings: list[str]
    selection: PreparedSelection


class JobError(BaseModel):
    code: str
    message: str


class TranslationJob(BaseModel):
    api_version: Version
    mode: Mode
    id: str
    status: Literal["uploading", "queued", "preparing", "extracting", "translating", "recognizing", "completed", "failed", "cancelled"]
    source_type: Literal["upload", "recording"]
    selection: Selection
    created_at: float
    updated_at: float
    progress: Progress | None
    result: TranslationResult | None
    error: JobError | None
    example_only: bool


class Limits(BaseModel):
    upload_bytes: int
    clip_seconds: int
    frames: int
    jobs: int
    result_ttl_seconds: int


class VocabularyLabel(BaseModel):
    id: str
    text: str


class VocabularyStatus(BaseModel):
    available: bool
    labels: list[VocabularyLabel]
    revision: str | None


class ServiceStatus(BaseModel):
    api_version: Version
    default_mode: Literal["auto"]
    vocabulary: VocabularyStatus
    state: Literal["loading", "ready", "failed"]
    error: str | None
    model: str
    sign_language: Literal["ASL"]
    example_only: bool
    active_jobs: int
    limits: Limits
