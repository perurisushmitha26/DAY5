
from unittest.mock import patch
from types import SimpleNamespace

from app import auth
from app import routes


def test_authentication_required(client):
    response = client.post("/sessions")

    assert response.status_code in (401, 403)


def test_invalid_api_key(client, monkeypatch):
    monkeypatch.setattr(
        auth,
        "API_KEYS",
        ["test-api-key"],
    )

    response = client.post(
        "/sessions",
        headers={"X-API-Key": "wrong-key"},
    )

    assert response.status_code in (401, 403)


def test_create_session(client, api_headers, monkeypatch):
    monkeypatch.setattr(
        auth,
        "API_KEYS",
        ["test-api-key"],
    )

    response = client.post(
        "/sessions",
        headers=api_headers,
    )

    assert response.status_code in (200, 201)


def test_session_isolation(client, api_headers, monkeypatch):
    monkeypatch.setattr(
        auth,
        "API_KEYS",
        ["test-api-key"],
    )

    first = client.post(
        "/sessions",
        headers=api_headers,
    )

    second = client.post(
        "/sessions",
        headers=api_headers,
    )

    assert first.status_code in (200, 201)
    assert second.status_code in (200, 201)

    first_data = first.json()
    second_data = second.json()

    first_id = first_data.get("id") or first_data.get("session_id")
    second_id = second_data.get("id") or second_data.get("session_id")

    assert first_id is not None
    assert second_id is not None
    assert first_id != second_id


def test_rate_limit_function():
    from app.rate_limit import check_rate_limit

    assert callable(check_rate_limit)


def test_streaming_response(client, api_headers, monkeypatch):
    monkeypatch.setattr(
        auth,
        "API_KEYS",
        ["test-api-key"],
    )

    monkeypatch.setattr(
        routes,
        "check_rate_limit",
        lambda *args, **kwargs: None,
    )

    first = client.post(
        "/sessions",
        headers=api_headers,
    )

    assert first.status_code in (200, 201)

    data = first.json()
    session_id = data.get("id") or data.get("session_id")

    assert session_id is not None

    chunks = [
        SimpleNamespace(text="Hello "),
        SimpleNamespace(text="from "),
        SimpleNamespace(text="mock Gemini!")
    ]

    with patch.object(
        routes.client.models,
        "generate_content_stream",
        return_value=iter(chunks),
    ):
        response = client.post(
            f"/sessions/{session_id}/chat",
            headers=api_headers,
            json={"message": "Hello"},
        )

    assert response.status_code == 200
    assert "Hello" in response.text

