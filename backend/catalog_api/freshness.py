from datetime import datetime, timezone

from .models import Dataset, FreshnessCheck, FreshnessStatus


def assess_freshness(dataset: Dataset, now: datetime) -> FreshnessCheck:
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("now must include a timezone")
    checked_at = now.astimezone(timezone.utc)
    updated_at = dataset.updated_at
    if updated_at is None:
        return FreshnessCheck(
            status=FreshnessStatus.UNKNOWN,
            checked_at=checked_at,
            updated_at=None,
            threshold_minutes=dataset.freshness_threshold_minutes,
            age_minutes=None,
        )
    updated_utc = updated_at.astimezone(timezone.utc)
    age_minutes = max(0.0, (checked_at - updated_utc).total_seconds() / 60)
    status = FreshnessStatus.FRESH if age_minutes <= dataset.freshness_threshold_minutes else FreshnessStatus.STALE
    return FreshnessCheck(
        status=status,
        checked_at=checked_at,
        updated_at=updated_utc,
        threshold_minutes=dataset.freshness_threshold_minutes,
        age_minutes=round(age_minutes, 2),
    )
