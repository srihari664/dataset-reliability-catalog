from datetime import datetime, timezone
from typing import Protocol

from .models import Dataset, Owner


class CatalogRepository(Protocol):
    """Read-only boundary for catalog metadata providers."""

    def list_datasets(self) -> list[Dataset]: ...
    def get_dataset(self, dataset_id: str) -> Dataset | None: ...
    def get_owner(self, owner_id: str) -> Owner | None: ...
    def list_owners(self) -> list[Owner]: ...


class FixtureCatalogRepository:
    """In-memory catalog populated only with synthetic records."""

    def __init__(self) -> None:
        owners = (
            Owner(id="team-analytics", name="Analytics Platform", email="analytics@example.test", team="Data Platform"),
            Owner(id="team-commerce", name="Commerce Insights", email="commerce@example.test", team="Business Intelligence"),
        )
        self._owners = {owner.id: owner for owner in owners}
        datasets = (
            Dataset(id="daily-orders", name="Daily Orders", description="Validated daily order facts for reporting.", domain="commerce", owner_id="team-commerce", updated_at=datetime(2026, 11, 30, 9, 0, tzinfo=timezone.utc), freshness_threshold_minutes=1440),
            Dataset(id="customer-health", name="Customer Health Snapshot", description="Synthetic customer health indicators derived from order activity.", domain="analytics", owner_id="team-analytics", updated_at=datetime(2026, 11, 28, 12, 0, tzinfo=timezone.utc), freshness_threshold_minutes=720, upstream=({"dataset_id": "daily-orders", "job_name": "build_customer_health"},)),
            Dataset(id="campaign-attribution", name="Campaign Attribution", description="Attribution summary for fictional campaign events.", domain="marketing", owner_id="team-analytics", updated_at=None, freshness_threshold_minutes=360),
        )
        self._datasets = {dataset.id: dataset for dataset in datasets}

    def list_datasets(self) -> list[Dataset]:
        return sorted(self._datasets.values(), key=lambda dataset: dataset.id)

    def get_dataset(self, dataset_id: str) -> Dataset | None:
        return self._datasets.get(dataset_id)

    def get_owner(self, owner_id: str) -> Owner | None:
        return self._owners.get(owner_id)

    def list_owners(self) -> list[Owner]:
        return sorted(self._owners.values(), key=lambda owner: owner.id)
