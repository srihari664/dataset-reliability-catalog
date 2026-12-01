from datetime import datetime, timezone
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query

from .freshness import assess_freshness
from .models import Dataset, DatasetDetail, DatasetPage, DatasetSummary, FreshnessStatus, OwnerPage
from .repository import CatalogRepository, FixtureCatalogRepository

app = FastAPI(
    title="Dataset Reliability Catalog API",
    version="0.1.0",
    description="Read-only catalog API backed by synthetic fixture metadata.",
)
_repository = FixtureCatalogRepository()


def get_repository() -> CatalogRepository:
    return _repository


def get_clock() -> datetime:
    return datetime.now(timezone.utc)


def to_summary(dataset: Dataset, repository: CatalogRepository, now: datetime) -> DatasetSummary:
    owner = repository.get_owner(dataset.owner_id)
    if owner is None:
        raise HTTPException(status_code=500, detail="Dataset owner metadata is unavailable")
    return DatasetSummary(
        id=dataset.id,
        name=dataset.name,
        description=dataset.description,
        domain=dataset.domain,
        owner=owner,
        freshness=assess_freshness(dataset, now),
    )


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/v1/owners", response_model=OwnerPage)
def list_owners(repository: Annotated[CatalogRepository, Depends(get_repository)]) -> OwnerPage:
    owners = repository.list_owners()
    return OwnerPage(items=owners, total=len(owners))


@app.get("/api/v1/datasets", response_model=DatasetPage)
def list_datasets(
    repository: Annotated[CatalogRepository, Depends(get_repository)],
    now: Annotated[datetime, Depends(get_clock)],
    search: Annotated[str | None, Query(min_length=1, max_length=100)] = None,
    owner_id: Annotated[str | None, Query(min_length=1, max_length=100)] = None,
    freshness: FreshnessStatus | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> DatasetPage:
    datasets = repository.list_datasets()
    if search is not None:
        needle = search.casefold()
        datasets = [
            dataset
            for dataset in datasets
            if any(
                needle in value.casefold()
                for value in (dataset.id, dataset.name, dataset.description, dataset.domain)
            )
        ]
    if owner_id is not None:
        datasets = [dataset for dataset in datasets if dataset.owner_id == owner_id]
    if freshness is not None:
        datasets = [
            dataset
            for dataset in datasets
            if assess_freshness(dataset, now).status == freshness
        ]

    total = len(datasets)
    items = [to_summary(dataset, repository, now) for dataset in datasets[offset : offset + limit]]
    return DatasetPage(items=items, total=total, limit=limit, offset=offset)


@app.get("/api/v1/datasets/{dataset_id}", response_model=DatasetDetail)
def get_dataset(
    dataset_id: str,
    repository: Annotated[CatalogRepository, Depends(get_repository)],
    now: Annotated[datetime, Depends(get_clock)],
) -> DatasetDetail:
    dataset = repository.get_dataset(dataset_id)
    if dataset is None:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return DatasetDetail(
        **to_summary(dataset, repository, now).model_dump(),
        upstream=dataset.upstream,
    )
