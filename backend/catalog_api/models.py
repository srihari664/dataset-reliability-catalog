from __future__ import annotations

from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, field_validator


class FreshnessStatus(StrEnum):
    FRESH = "FRESH"
    STALE = "STALE"
    UNKNOWN = "UNKNOWN"


class Owner(BaseModel):
    model_config = ConfigDict(frozen=True)
    id: str
    name: str
    email: str
    team: str


class UpstreamReference(BaseModel):
    model_config = ConfigDict(frozen=True)
    dataset_id: str
    job_name: str


class Dataset(BaseModel):
    model_config = ConfigDict(frozen=True)
    id: str
    name: str
    description: str
    domain: str
    owner_id: str
    updated_at: datetime | None
    freshness_threshold_minutes: int = Field(gt=0)
    upstream: tuple[UpstreamReference, ...] = ()

    @field_validator("updated_at")
    @classmethod
    def timestamp_must_be_aware(cls, value: datetime | None) -> datetime | None:
        if value is not None and (value.tzinfo is None or value.utcoffset() is None):
            raise ValueError("updated_at must include a timezone")
        return value


class FreshnessCheck(BaseModel):
    model_config = ConfigDict(frozen=True)
    status: FreshnessStatus
    checked_at: datetime
    updated_at: datetime | None
    threshold_minutes: int
    age_minutes: float | None


class DatasetSummary(BaseModel):
    id: str
    name: str
    description: str
    domain: str
    owner: Owner
    freshness: FreshnessCheck


class DatasetDetail(DatasetSummary):
    upstream: tuple[UpstreamReference, ...]


class DatasetPage(BaseModel):
    items: list[DatasetSummary]
    total: int
    limit: int
    offset: int


class OwnerPage(BaseModel):
    items: list[Owner]
    total: int
