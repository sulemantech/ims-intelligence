"""Read tools the agent can call to query the mock FocusIMS API. Every tool
follows the same shape:

    1. Build a `params` dict from whatever filter arguments were actually
       given (skip any that are None — an omitted filter should mean "don't
       filter on this," not "filter for the literal value None").
    2. Call `call_api(ctx, "GET", <path>, params=params)` (or, for a
       single-resource-by-id lookup, embed the id directly in the path
       instead of using params).
    3. Return whatever call_api gives back — call_api already parses the
       JSON response, so these functions don't touch httpx directly at all.

These are deliberately thin — all the actual logic (auth, filtering,
permissions) lives in the mock API itself (backend/app/api/routers/) and in
call_api. A tool's only job is "know which endpoint and which filter names
this piece of data lives behind."
"""

import datetime as dt

from app.agent.tools.client import call_api
from app.agent.tools.context import ToolContext


def get_company(ctx: ToolContext) -> dict:
    """No parameters, single-resource endpoint. GET /api/company.
    The simplest possible shape: no params dict needed at all, just call
    call_api directly and return its result.
    """
    return call_api(ctx,"GET", "/api/company")
    

def get_project(ctx: ToolContext, project_id: int) -> dict:
    """Path-parameter shape: the id is part of the URL, not a query param.
    GET /api/projects/{project_id} — build the path with an f-string.
    """
    return call_api(ctx,"GET", f"/api/projects/{project_id}")
    

def get_projects(ctx: ToolContext, status: str | None = None, client_id: int | None = None) -> list:
    """Simple-filters shape: GET /api/projects with optional ?status=...
    and/or ?client_id=... query params.

    Build params as a dict containing only the filters that were actually
    passed (not None) — e.g.
        params = {}
        if status is not None:
            params["status"] = status
        if client_id is not None:
            params["client_id"] = client_id
    then call_api(ctx, "GET", "/api/projects", params=params).
    (An empty dict is fine to pass as params — httpx just sends no query
    string, same as passing None.)
    """
    params = {}
    if status is not None:
        params["status"] = status
    if client_id is not None:
        params["client_id"] = client_id
    return call_api(ctx, "GET", "/api/projects", params=params)


def get_assets(ctx: ToolContext, project_id: int | None = None, inspection_overdue_only: bool = False) -> list:
    """Filter + boolean-flag shape: GET /api/assets with optional
    ?project_id=... and a boolean ?inspection_overdue_only=true/false.

    Same params-dict pattern as get_projects, but note inspection_overdue_only
    defaults to False (not None) and matching the API's own default — you
    still only need to include it in params when you want to override that
    default to True (including inspection_overdue_only=false explicitly is
    harmless too, just unnecessary).
    """
    params = {}
    if project_id is not None:
        params["project_id"] = project_id
    if inspection_overdue_only:
        params["inspection_overdue_only"] = inspection_overdue_only
    return call_api(ctx, "GET", "/api/assets", params=params)


def get_clients(ctx: ToolContext, status: str | None = None) -> list:
    params = {}
    if status is not None:
        params["status"] = status
    return call_api(ctx, "GET", "/api/clients", params=params)


def get_personnel(
    ctx: ToolContext,
    project_id: int | None = None,
    department: str | None = None,
    is_active: bool = True,
) -> list:
    # is_active has a real (non-None) default in the API itself, so unlike
    # the "omit if None" filters above, it's always sent explicitly.
    params: dict = {"is_active": is_active}
    if project_id is not None:
        params["project_id"] = project_id
    if department is not None:
        params["department"] = department
    return call_api(ctx, "GET", "/api/personnel", params=params)


def get_training_records(ctx: ToolContext, employee_id: int | None = None, status: str | None = None) -> list:
    params = {}
    if employee_id is not None:
        params["employee_id"] = employee_id
    if status is not None:
        params["status"] = status
    return call_api(ctx, "GET", "/api/training", params=params)


def get_risks(
    ctx: ToolContext,
    project_id: int | None = None,
    status: str | None = None,
    min_rating: str | None = None,
    review_due_only: bool = False,
) -> list:
    params = {}
    if project_id is not None:
        params["project_id"] = project_id
    if status is not None:
        params["status"] = status
    if min_rating is not None:
        params["min_rating"] = min_rating
    if review_due_only:
        params["review_due_only"] = review_due_only
    return call_api(ctx, "GET", "/api/risks", params=params)


def get_incidents(
    ctx: ToolContext,
    project_id: int | None = None,
    since: dt.date | None = None,
    category: str | None = None,
) -> list:
    params = {}
    if project_id is not None:
        params["project_id"] = project_id
    if since is not None:
        params["since"] = since.isoformat()
    if category is not None:
        params["category"] = category
    return call_api(ctx, "GET", "/api/incidents", params=params)


def get_corrective_actions(ctx: ToolContext, status: str | None = None, overdue_only: bool = False) -> list:
    params = {}
    if status is not None:
        params["status"] = status
    if overdue_only:
        params["overdue_only"] = overdue_only
    return call_api(ctx, "GET", "/api/actions", params=params)


def get_suppliers(ctx: ToolContext, min_rating: float | None = None) -> list:
    params = {}
    if min_rating is not None:
        params["min_rating"] = min_rating
    return call_api(ctx, "GET", "/api/suppliers", params=params)


def get_documents(ctx: ToolContext, document_type: str | None = None, status: str | None = None) -> list:
    params = {}
    if document_type is not None:
        params["document_type"] = document_type
    if status is not None:
        params["status"] = status
    return call_api(ctx, "GET", "/api/documents", params=params)


def get_field_reports(ctx: ToolContext, project_id: int | None = None, status: str | None = None) -> list:
    params = {}
    if project_id is not None:
        params["project_id"] = project_id
    if status is not None:
        params["status"] = status
    return call_api(ctx, "GET", "/api/field-reports", params=params)


def get_audits(ctx: ToolContext, standard: str | None = None) -> list:
    params = {}
    if standard is not None:
        params["standard"] = standard
    return call_api(ctx, "GET", "/api/audits", params=params)


def get_complaints(ctx: ToolContext, status: str | None = None) -> list:
    params = {}
    if status is not None:
        params["status"] = status
    return call_api(ctx, "GET", "/api/complaints", params=params)
