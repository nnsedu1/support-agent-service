import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app, raise_server_exceptions=False)


def _error(response) -> dict:
    return response.json()["error"]


# Custom exceptions
def test_not_found_returns_404():
    r = client.get("/demo/not-found/42")
    assert r.status_code == 404
    assert _error(r)["code"] == "NOT_FOUND"
    assert "42" in _error(r)["message"]
    assert "request_id" in _error(r)


def test_validation_error_returns_422():
    r = client.get("/demo/validation-error")
    assert r.status_code == 422
    assert _error(r)["code"] == "VALIDATION_ERROR"
    assert "request_id" in _error(r)


def test_service_unavailable_returns_503():
    r = client.get("/demo/service-unavailable")
    assert r.status_code == 503
    assert _error(r)["code"] == "SERVICE_UNAVAILABLE"
    assert "ticket-store" in _error(r)["message"]
    assert "request_id" in _error(r)


# FastAPI built-in 404
def test_unknown_route_returns_404_with_envelope():
    r = client.get("/this/does/not/exist")
    assert r.status_code == 404
    assert _error(r)["code"] == "HTTP_ERROR"
    assert "request_id" in _error(r)


# Catch-all 500
def test_unhandled_exception_returns_500():
    r = client.get("/demo/unhandled")
    assert r.status_code == 500
    assert _error(r)["code"] == "INTERNAL_ERROR"
    assert "request_id" in _error(r)


# Envelope shape
def test_error_envelope_always_has_three_keys():
    endpoints = [
        "/demo/not-found/1",
        "/demo/validation-error",
        "/demo/service-unavailable",
        "/demo/unhandled",
        "/nonexistent",
    ]
    for path in endpoints:
        r = client.get(path)
        err = _error(r)
        assert set(err.keys()) == {"code", "message", "request_id"}, f"Bad envelope at {path}: {err}"


# Happy path — existing routes still work
def test_root_still_works():
    r = client.get("/")
    assert r.status_code == 200
    assert r.json() == {"message": "Support Agent Service"}


def test_health_still_works():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["health"] == "ok"


def test_status_still_works():
    r = client.get("/status")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}