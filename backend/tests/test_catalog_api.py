from datetime import datetime, timezone

from fastapi.testclient import TestClient

from catalog_api.main import app, get_clock

client = TestClient(app)


def fixed_clock() -> datetime:
    return datetime(2026, 11, 30, 12, 0, tzinfo=timezone.utc)


def test_health_endpoint() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_list_includes_owner_freshness_and_stable_order() -> None:
    app.dependency_overrides[get_clock] = fixed_clock
    try:
        response = client.get("/api/v1/datasets")
    finally:
        app.dependency_overrides.clear()
    body = response.json()
    assert response.status_code == 200
    assert body["total"] == 3
    assert [item["id"] for item in body["items"]] == ["campaign-attribution", "customer-health", "daily-orders"]
    assert body["items"][0]["freshness"]["status"] == "UNKNOWN"
    assert body["items"][2]["owner"]["id"] == "team-commerce"
    assert body["items"][2]["freshness"]["status"] == "FRESH"


def test_stale_filter() -> None:
    app.dependency_overrides[get_clock] = fixed_clock
    try:
        response = client.get("/api/v1/datasets", params={"freshness": "STALE", "limit": 1})
    finally:
        app.dependency_overrides.clear()
    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert response.json()["items"][0]["id"] == "customer-health"


def test_search_and_owner_filters() -> None:
    response = client.get("/api/v1/datasets", params={"search": "daily", "owner_id": "team-commerce"})
    assert response.status_code == 200
    assert response.json()["items"][0]["id"] == "daily-orders"


def test_detail_includes_lineage() -> None:
    app.dependency_overrides[get_clock] = fixed_clock
    try:
        response = client.get("/api/v1/datasets/customer-health")
    finally:
        app.dependency_overrides.clear()
    assert response.status_code == 200
    assert response.json()["upstream"] == [{"dataset_id": "daily-orders", "job_name": "build_customer_health"}]


def test_unknown_dataset_is_404() -> None:
    assert client.get("/api/v1/datasets/not-real").status_code == 404


def test_pagination_validation() -> None:
    assert client.get("/api/v1/datasets", params={"limit": 0}).status_code == 422
    assert client.get("/api/v1/datasets", params={"limit": 101}).status_code == 422
    assert client.get("/api/v1/datasets", params={"offset": -1}).status_code == 422
