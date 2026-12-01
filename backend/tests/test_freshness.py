from datetime import datetime, timedelta, timezone

import pytest
from pydantic import ValidationError

from catalog_api.freshness import assess_freshness
from catalog_api.models import Dataset, FreshnessStatus


def make_dataset(updated_at: datetime | None) -> Dataset:
    return Dataset(id="test-dataset", name="Test Dataset", description="Synthetic test fixture", domain="test", owner_id="test-owner", updated_at=updated_at, freshness_threshold_minutes=60)


def test_freshness_is_fresh_at_threshold_boundary() -> None:
    now = datetime(2026, 11, 30, 12, 0, tzinfo=timezone.utc)
    result = assess_freshness(make_dataset(now - timedelta(minutes=60)), now)
    assert result.status == FreshnessStatus.FRESH
    assert result.age_minutes == 60


def test_freshness_is_stale_after_threshold() -> None:
    now = datetime(2026, 11, 30, 12, 0, tzinfo=timezone.utc)
    assert assess_freshness(make_dataset(now - timedelta(minutes=60, seconds=1)), now).status == FreshnessStatus.STALE


def test_missing_timestamp_is_unknown() -> None:
    result = assess_freshness(make_dataset(None), datetime(2026, 11, 30, tzinfo=timezone.utc))
    assert result.status == FreshnessStatus.UNKNOWN
    assert result.age_minutes is None


def test_utc_offsets_are_normalized() -> None:
    now = datetime(2026, 11, 30, 14, 0, tzinfo=timezone(timedelta(hours=2)))
    result = assess_freshness(make_dataset(datetime(2026, 11, 30, 11, 30, tzinfo=timezone.utc)), now)
    assert result.checked_at == datetime(2026, 11, 30, 12, 0, tzinfo=timezone.utc)
    assert result.age_minutes == 30


def test_naive_dataset_timestamp_is_rejected() -> None:
    with pytest.raises(ValidationError):
        make_dataset(datetime(2026, 11, 30, 12, 0))


def test_naive_clock_is_rejected() -> None:
    dataset = make_dataset(datetime(2026, 11, 30, 11, 0, tzinfo=timezone.utc))
    with pytest.raises(ValueError, match="timezone"):
        assess_freshness(dataset, datetime(2026, 11, 30, 12, 0))
