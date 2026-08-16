"""Builds the LangChain tool objects the agent's LLM node can call.

Critically, this is a FACTORY (build_tools(ctx)), not a static list. The
LLM must never see or control `ctx` — if it could set its own auth token or
role, that would defeat the entire point of using the requesting user's own
JWT for tool calls. So each tool wrapper is a closure that captures this
specific request's ctx, built fresh per request, with a signature (and a
docstring — which becomes the tool's description the model sees) that
exposes only the real filter parameters.
"""

import datetime as dt

from langchain_core.tools import tool

from app.agent.tools import read_tools
from app.agent.tools.context import ToolContext


def build_tools(ctx: ToolContext) -> list:
    """Build this request's tool list, each one bound to `ctx` via closure."""

    @tool
    def get_company_tool() -> dict:
        """Get the company's profile: name, industry, employee count."""
        return read_tools.get_company(ctx)

    @tool
    def get_project_tool(project_id: int) -> dict:
        """Get a single project by its ID, with full detail."""
        return read_tools.get_project(ctx, project_id=project_id)

    @tool
    def get_projects_tool(status: str | None = None, client_id: int | None = None) -> list:
        """List projects, optionally filtered by status or client ID."""
        return read_tools.get_projects(ctx, status=status, client_id=client_id)

    @tool
    def get_assets_tool(project_id: int | None = None, inspection_overdue_only: bool = False) -> list:
        """List assets (plant, equipment). Set inspection_overdue_only=True
        to find assets whose safety inspection is overdue."""
        return read_tools.get_assets(ctx, project_id=project_id, inspection_overdue_only=inspection_overdue_only)

    @tool
    def get_clients_tool(status: str | None = None) -> list:
        """List clients, optionally filtered by status."""
        return read_tools.get_clients(ctx, status=status)

    @tool
    def get_personnel_tool(
        project_id: int | None = None,
        department: str | None = None,
        is_active: bool = True,
    ) -> list:
        """List employees, optionally filtered by project, department, and
        active-employment status (defaults to only currently active staff)."""
        return read_tools.get_personnel(ctx, project_id=project_id, department=department, is_active=is_active)

    @tool
    def get_training_records_tool(employee_id: int | None = None, status: str | None = None) -> list:
        """List training/certification records, optionally filtered by
        employee or status (e.g. 'expired') — use to check staff competency
        and certification compliance."""
        return read_tools.get_training_records(ctx, employee_id=employee_id, status=status)

    @tool
    def get_risks_tool(
        project_id: int | None = None,
        status: str | None = None,
        min_rating: str | None = None,
        review_due_only: bool = False,
    ) -> list:
        """List risks. Set review_due_only=True to find high/critical risks
        overdue for their required review."""
        return read_tools.get_risks(ctx, project_id=project_id, status=status, min_rating=min_rating, review_due_only=review_due_only)

    @tool
    def get_incidents_tool(
        project_id: int | None = None,
        since: dt.date | None = None,
        category: str | None = None,
    ) -> list:
        """List safety/quality incidents, optionally filtered by project,
        a start date, or category — use to check for recurring incidents."""
        return read_tools.get_incidents(ctx, project_id=project_id, since=since, category=category)

    @tool
    def get_corrective_actions_tool(status: str | None = None, overdue_only: bool = False) -> list:
        """List corrective actions raised against incidents, audits, risks
        or complaints. Set overdue_only=True to find actions past their due
        date and not yet completed."""
        return read_tools.get_corrective_actions(ctx, status=status, overdue_only=overdue_only)

    @tool
    def get_suppliers_tool(min_rating: float | None = None) -> list:
        """List suppliers, optionally filtered to only those at or above a
        minimum performance rating — omit min_rating to find underperformers
        by inspecting the full list."""
        return read_tools.get_suppliers(ctx, min_rating=min_rating)

    @tool
    def get_documents_tool(document_type: str | None = None, status: str | None = None) -> list:
        """List controlled documents (policies, procedures, permits,
        certificates), optionally filtered by type or status (e.g.
        'outdated') — use to check document control compliance."""
        return read_tools.get_documents(ctx, document_type=document_type, status=status)

    @tool
    def get_field_reports_tool(project_id: int | None = None, status: str | None = None) -> list:
        """List field reports submitted from site, optionally filtered by
        project or status (e.g. 'incomplete')."""
        return read_tools.get_field_reports(ctx, project_id=project_id, status=status)

    @tool
    def get_audits_tool(standard: str | None = None) -> list:
        """List internal/external audits, optionally filtered by the
        standard audited against (e.g. 'ISO9001')."""
        return read_tools.get_audits(ctx, standard=standard)

    @tool
    def get_complaints_tool(status: str | None = None) -> list:
        """List client complaints, optionally filtered by status (e.g.
        'open') — use to check for unresolved complaints."""
        return read_tools.get_complaints(ctx, status=status)

    return [
        get_company_tool,
        get_project_tool,
        get_projects_tool,
        get_assets_tool,
        get_clients_tool,
        get_personnel_tool,
        get_training_records_tool,
        get_risks_tool,
        get_incidents_tool,
        get_corrective_actions_tool,
        get_suppliers_tool,
        get_documents_tool,
        get_field_reports_tool,
        get_audits_tool,
        get_complaints_tool,
    ]
