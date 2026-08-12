"""Thin wrapper around Ollama's chat API — the one place in the codebase
that actually talks to the LLM. Everything above this (prompt construction,
the agent graph later on) works with plain message lists; this module is
the only thing that knows about Ollama's specific HTTP contract.
"""

import httpx

from app.core.config import get_settings


def chat_completion(
    messages: list[dict[str, str]],
    model: str | None = None,
    base_url: str | None = None,
    timeout: float = 120.0,
) -> str:
    """Send a chat request to Ollama and return the assistant's reply text.

    Args:
        messages: a list of {"role": ..., "content": ...} dicts, e.g.
            [{"role": "system", "content": "You are a helpful assistant."},
             {"role": "user", "content": "What is ISO 9001?"}]
            — the standard chat-message format most LLM chat APIs share
            (OpenAI, Ollama, Anthropic all use variations of this shape).
        model: Ollama model name to use. Defaults to settings.ollama_model
            ("qwen3") if not given.
        base_url: Ollama server URL. Defaults to settings.ollama_base_url
            ("http://localhost:11434") if not given.
        timeout: request timeout in seconds. LLM generation can be slow
            (especially on CPU, especially for a longer answer), so this
            defaults higher than a typical API call's timeout.

    Returns:
        Just the reply text (a plain string) — not the full JSON response.
        Callers shouldn't need to know Ollama's response envelope shape.

    Steps:
      1. Fall back to settings for model/base_url if not explicitly passed
         (`settings = get_settings()`, then `model = model or settings.ollama_model`,
         same pattern for base_url).
      2. POST to f"{base_url}/api/chat" with JSON body
         `{"model": model, "messages": messages, "stream": False}`
         (stream=False is important — without it Ollama sends back a
         sequence of partial-response JSON chunks instead of one complete
         JSON object, which would break the simple `.json()` parsing below).
      3. Use `httpx.post(url, json=body, timeout=timeout)`, then
         `response.raise_for_status()` so a server error (e.g. model not
         pulled, server down) raises immediately with a clear error rather
         than failing confusingly later when you try to read a response
         that doesn't have the shape you expected.
      4. Parse the reply out: `response.json()["message"]["content"]`.
    """
    settings = get_settings()
    model = model or settings.ollama_model
    base_url = base_url or settings.ollama_base_url
    url = f"{base_url}/api/chat"
    body = {"model": model, "messages": messages, "stream": False}
    response = httpx.post(url, json=body, timeout=timeout)
    response.raise_for_status()

    return response.json()["message"]["content"]
