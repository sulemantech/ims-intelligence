"""The one place every agent tool goes through to reach the mock FocusIMS
API. Centralizing this (rather than each tool making its own httpx calls)
means auth injection, request-id logging, and error handling are
consistent across all ~15 tools instead of copy-pasted 15 times.
"""

import httpx

from app.agent.tools.context import ToolContext
from app.core.logging import get_logger

logger = get_logger(__name__)


def call_api(
    ctx: ToolContext,
    method: str,
    path: str,
    params: dict | None = None,
    json: dict | None = None,
    timeout: float = 30.0,
) -> dict | list:
    """Make an authenticated call to the mock FocusIMS API as the requesting user.

    Args:
        ctx: carries the user's own JWT, the API base URL, and the
            request_id this call should be logged under.
        method: HTTP method, e.g. "GET", "POST", "PATCH".
        path: API path starting with "/", e.g. "/api/risks". Combined with
            ctx.base_url to form the full URL.
        params: query string parameters (for GET filters like ?status=open).
        json: request body (for POST/PATCH).
        timeout: request timeout in seconds.

    Returns:
        The parsed JSON response body — a dict for a single-resource
        endpoint (e.g. GET /api/company) or a list for a collection
        endpoint (e.g. GET /api/risks).

    Steps:
      1. Build the full URL: `url = f"{ctx.base_url}{path}"`.
      2. Build the auth header: `headers = {"Authorization": f"Bearer {ctx.user_token}"}`
         — this is what makes the call "as the requesting user" rather than
         some separate service identity; the mock API's RBAC then applies
         exactly as it would for that user acting directly.
      3. Log the call BEFORE making it, so a call that hangs or fails still
         leaves a trace: `logger.info("tool_api_call", request_id=ctx.request_id,
         method=method, path=path)`.
      4. Make the request: `response = httpx.request(method, url, headers=headers,
         params=params, json=json, timeout=timeout)`.
      5. `response.raise_for_status()` — a failed call (403 from RBAC, 404,
         500, etc.) should raise immediately and loudly. Don't swallow
         errors here; the tool/agent layer above decides how to handle a
         failure, but this function's job is just to surface it honestly.
      6. Return `response.json()`.
    """
    url = f"{ctx.base_url}{path}"
    headers = {"Authorization": f"Bearer {ctx.user_token}"}
    logger.info("tool_api_call", request_id=ctx.request_id, method=method, path=path)
    response = httpx.request(method, url, headers=headers, params=params, json=json, timeout=timeout)
    response.raise_for_status()
    return response.json()
