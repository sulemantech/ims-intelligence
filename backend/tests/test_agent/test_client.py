import httpx
import pytest

from app.agent.tools.client import call_api
from app.agent.tools.context import ToolContext


class _FakeResponse:
    def __init__(self, payload):
        self._payload = payload

    def raise_for_status(self):
        pass

    def json(self):
        return self._payload


def _ctx(**overrides) -> ToolContext:
    defaults = dict(user_token="fake-jwt-token", request_id="req-123", base_url="http://localhost:8000", role="manager")
    defaults.update(overrides)
    return ToolContext(**defaults)


def test_call_api_sends_bearer_token_from_context(monkeypatch):
    captured = {}

    def fake_request(method, url, headers=None, params=None, json=None, timeout=None):
        captured["headers"] = headers
        return _FakeResponse({"id": 1})

    monkeypatch.setattr(httpx, "request", fake_request)

    call_api(_ctx(user_token="abc123"), "GET", "/api/risks")

    assert captured["headers"] == {"Authorization": "Bearer abc123"}


def test_call_api_builds_url_from_base_url_and_path(monkeypatch):
    captured = {}

    def fake_request(method, url, headers=None, params=None, json=None, timeout=None):
        captured["url"] = url
        return _FakeResponse([])

    monkeypatch.setattr(httpx, "request", fake_request)

    call_api(_ctx(base_url="http://localhost:8000"), "GET", "/api/risks")

    assert captured["url"] == "http://localhost:8000/api/risks"


def test_call_api_passes_through_method_params_and_json(monkeypatch):
    captured = {}

    def fake_request(method, url, headers=None, params=None, json=None, timeout=None):
        captured["method"] = method
        captured["params"] = params
        captured["json"] = json
        return _FakeResponse({"ok": True})

    monkeypatch.setattr(httpx, "request", fake_request)

    call_api(_ctx(), "POST", "/api/actions", params={"status": "open"}, json={"title": "Fix it"})

    assert captured["method"] == "POST"
    assert captured["params"] == {"status": "open"}
    assert captured["json"] == {"title": "Fix it"}


def test_call_api_returns_parsed_json_body(monkeypatch):
    def fake_request(method, url, headers=None, params=None, json=None, timeout=None):
        return _FakeResponse([{"id": 1, "title": "Risk A"}, {"id": 2, "title": "Risk B"}])

    monkeypatch.setattr(httpx, "request", fake_request)

    result = call_api(_ctx(), "GET", "/api/risks")

    assert result == [{"id": 1, "title": "Risk A"}, {"id": 2, "title": "Risk B"}]


def test_call_api_raises_on_http_error(monkeypatch):
    class _ErrorResponse:
        def raise_for_status(self):
            raise RuntimeError("simulated 403 from RBAC")

    def fake_request(method, url, headers=None, params=None, json=None, timeout=None):
        return _ErrorResponse()

    monkeypatch.setattr(httpx, "request", fake_request)

    with pytest.raises(RuntimeError):
        call_api(_ctx(), "GET", "/api/risks")
