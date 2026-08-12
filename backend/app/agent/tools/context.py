"""ToolContext carries the requesting user's own identity through every tool
call, so an agent-issued request enforces exactly the same RBAC as if that
user had clicked the equivalent button in the UI — never a blanket
service-account with more access than the human actually has.
"""

from dataclasses import dataclass


@dataclass
class ToolContext:
    user_token: str  # the requesting user's own JWT, forwarded as-is
    request_id: str  # correlates every tool call in one agent run for the audit trail
    base_url: str  # the mock FocusIMS API's base URL (our own FastAPI backend)
    role: str  # the requesting user's role (admin/manager/viewer) — write tools check this
