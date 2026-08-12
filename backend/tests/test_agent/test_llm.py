import httpx
import pytest

from app.agent.llm import chat_completion
from app.core.config import get_settings


class _FakeResponse:
    def __init__(self, payload: dict):
        self._payload = payload

    def raise_for_status(self) -> None:
        pass

    def json(self) -> dict:
        return self._payload


def test_chat_completion_posts_correct_request_shape(monkeypatch):
    captured = {}

    def fake_post(url, json, timeout):
        captured["url"] = url
        captured["json"] = json
        captured["timeout"] = timeout
        return _FakeResponse({"message": {"role": "assistant", "content": "hello there"}})

    monkeypatch.setattr(httpx, "post", fake_post)

    result = chat_completion(
        [{"role": "user", "content": "hi"}], model="qwen3", base_url="http://localhost:11434"
    )

    assert result == "hello there"
    assert captured["url"] == "http://localhost:11434/api/chat"
    assert captured["json"] == {
        "model": "qwen3",
        "messages": [{"role": "user", "content": "hi"}],
        "stream": False,
    }


def test_chat_completion_falls_back_to_settings_for_model_and_base_url(monkeypatch):
    captured = {}

    def fake_post(url, json, timeout):
        captured["url"] = url
        captured["json"] = json
        return _FakeResponse({"message": {"content": "ok"}})

    monkeypatch.setattr(httpx, "post", fake_post)

    chat_completion([{"role": "user", "content": "hi"}])

    settings = get_settings()
    assert captured["url"] == f"{settings.ollama_base_url}/api/chat"
    assert captured["json"]["model"] == settings.ollama_model


def test_chat_completion_propagates_http_errors(monkeypatch):
    class _ErrorResponse:
        def raise_for_status(self):
            raise RuntimeError("simulated Ollama server error")

    def fake_post(url, json, timeout):
        return _ErrorResponse()

    monkeypatch.setattr(httpx, "post", fake_post)

    with pytest.raises(RuntimeError):
        chat_completion([{"role": "user", "content": "hi"}])


def test_chat_completion_against_real_ollama_returns_nonempty_string():
    """Real integration test — hits your actual local Ollama server (qwen3
    already pulled). No mocking: proves the wrapper works against the real
    thing, not just against a fake shaped like it.
    """
    result = chat_completion([{"role": "user", "content": "Reply with exactly one word: hello"}])
    assert isinstance(result, str)
    assert len(result.strip()) > 0
