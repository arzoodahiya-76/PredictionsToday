from fastapi.testclient import TestClient

from backend.main import app


client = TestClient(app)


def test_root_endpoint():

    response = client.get("/")

    assert response.status_code == 200

    assert (
        response.json()["application"]
        == "PredictionsToday"
    )


def test_health_endpoint():

    response = client.get("/api/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "healthy"

    assert data["expected_datasets"] == 9

    assert isinstance(
        data["datasets_ready"],
        bool
    )


def test_dataset_list_endpoint():

    response = client.get("/api/datasets")

    assert response.status_code == 200

    assert (
        response.json()["total_datasets"] == 9
    )


def test_unknown_dataset():

    response = client.get(
        "/api/datasets/invalid/profile"
    )

    assert response.status_code == 404