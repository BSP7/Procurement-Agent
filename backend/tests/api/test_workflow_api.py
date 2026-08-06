from unittest.mock import patch


def test_start_workflow(client):
    with patch("app.services.workflow_service.threading.Thread") as mock_thread:
        response = client.post(
            "/api/v1/workflows/start", json={"request": "Buy 2 laptops"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "id" in data
        assert data["status"] == "pending"
        assert mock_thread.called


def test_get_workflows(client, db_session):
    response = client.get("/api/v1/workflows")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_workflow_by_id(client):
    with patch("app.services.workflow_service.threading.Thread"):
        start_res = client.post(
            "/api/v1/workflows/start", json={"request": "Buy 2 laptops"}
        )
        wf_id = start_res.json()["id"]

    response = client.get(f"/api/v1/workflows/{wf_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == wf_id
    assert data["status"] == "pending"


def test_get_workflow_not_found(client):
    response = client.get("/api/v1/workflows/invalid-id")
    assert response.status_code == 404


def test_cancel_workflow(client):
    with patch("app.services.workflow_service.threading.Thread"):
        start_res = client.post(
            "/api/v1/workflows/start", json={"request": "Buy 2 laptops"}
        )
        wf_id = start_res.json()["id"]

    cancel_res = client.post(f"/api/v1/workflows/{wf_id}/cancel")
    assert cancel_res.status_code == 200
    data = cancel_res.json()
    assert data["status"] == "cancelled"


def test_cancel_workflow_not_found(client):
    response = client.post("/api/v1/workflows/invalid-id/cancel")
    assert response.status_code == 404


def test_get_events(client):
    with patch("app.services.workflow_service.threading.Thread"):
        start_res = client.post(
            "/api/v1/workflows/start", json={"request": "Buy 2 laptops"}
        )
        wf_id = start_res.json()["id"]

    res = client.get(f"/api/v1/workflows/{wf_id}/events")
    assert res.status_code == 200
    assert isinstance(res.json(), list)


def test_get_executions(client):
    with patch("app.services.workflow_service.threading.Thread"):
        start_res = client.post(
            "/api/v1/workflows/start", json={"request": "Buy 2 laptops"}
        )
        wf_id = start_res.json()["id"]

    res = client.get(f"/api/v1/workflows/{wf_id}/executions")
    assert res.status_code == 200
    assert isinstance(res.json(), list)


def test_validation_error(client):
    response = client.post("/api/v1/workflows/start", json={"invalid_field": "test"})
    assert response.status_code == 422


def test_get_workflow_report(client):
    with patch("app.services.workflow_service.threading.Thread"):
        start_res = client.post(
            "/api/v1/workflows/start", json={"request": "Buy 2 laptops"}
        )
        wf_id = start_res.json()["id"]

    res = client.get(f"/api/v1/workflows/{wf_id}/report")
    assert res.status_code == 200
    data = res.json()
    assert "report_markdown" in data
    assert f"Procurement Execution Report: {wf_id}" in data["report_markdown"]


def test_get_workflow_report_not_found(client):
    response = client.get("/api/v1/workflows/invalid-id/report")
    assert response.status_code == 404
