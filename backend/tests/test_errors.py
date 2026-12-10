from fastapi.testclient import TestClient


def test_unknown_routes_use_the_error_contract(client: TestClient) -> None:
    response = client.get("/api/does-not-exist")

    assert response.status_code == 404
    assert response.json() == {"error": {"code": "NOT_FOUND", "message": "Not Found", "details": None}}
