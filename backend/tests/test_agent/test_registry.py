from app.agent.tools import read_tools
from app.agent.tools.context import ToolContext
from app.agent.tools.registry import build_tools


def _ctx() -> ToolContext:
    return ToolContext(user_token="tok", request_id="req-1", base_url="http://localhost:8000", role="viewer")


def _find(tools, name):
    matches = [t for t in tools if t.name == name]
    assert matches, f"no tool named {name!r} in {[t.name for t in tools]}"
    return matches[0]


def test_build_tools_includes_the_three_tools():
    tools = build_tools(_ctx())
    names = {t.name for t in tools}
    assert {"get_company_tool", "get_projects_tool", "get_risks_tool"} <= names


def test_every_tool_has_a_nonempty_description():
    tools = build_tools(_ctx())
    for t in tools:
        assert t.description and len(t.description.strip()) > 0, f"{t.name} has no description"


def test_ctx_is_not_part_of_any_tools_visible_schema():
    tools = build_tools(_ctx())
    for t in tools:
        assert "ctx" not in t.args, f"{t.name} leaks ctx into its LLM-visible schema"


def test_get_company_tool_invokes_read_tools_get_company_with_bound_ctx(monkeypatch):
    captured = {}

    def fake_get_company(ctx):
        captured["ctx"] = ctx
        return {"id": 1, "name": "SouthernBuild"}

    monkeypatch.setattr(read_tools, "get_company", fake_get_company)

    ctx = _ctx()
    tool = _find(build_tools(ctx), "get_company_tool")
    result = tool.invoke({})

    assert captured["ctx"] is ctx
    assert result == {"id": 1, "name": "SouthernBuild"}


def test_get_projects_tool_forwards_filters_to_read_tools(monkeypatch):
    captured = {}

    def fake_get_projects(ctx, status=None, client_id=None):
        captured.update(status=status, client_id=client_id)
        return []

    monkeypatch.setattr(read_tools, "get_projects", fake_get_projects)

    tool = _find(build_tools(_ctx()), "get_projects_tool")
    tool.invoke({"status": "active", "client_id": 7})

    assert captured == {"status": "active", "client_id": 7}


def test_get_risks_tool_forwards_review_due_only_flag(monkeypatch):
    captured = {}

    def fake_get_risks(ctx, project_id=None, status=None, min_rating=None, review_due_only=False):
        captured["review_due_only"] = review_due_only
        return []

    monkeypatch.setattr(read_tools, "get_risks", fake_get_risks)

    tool = _find(build_tools(_ctx()), "get_risks_tool")
    tool.invoke({"review_due_only": True})

    assert captured["review_due_only"] is True


def test_build_tools_includes_all_fifteen_tools():
    tools = build_tools(_ctx())
    names = {t.name for t in tools}
    assert names == {
        "get_company_tool",
        "get_project_tool",
        "get_projects_tool",
        "get_assets_tool",
        "get_clients_tool",
        "get_personnel_tool",
        "get_training_records_tool",
        "get_risks_tool",
        "get_incidents_tool",
        "get_corrective_actions_tool",
        "get_suppliers_tool",
        "get_documents_tool",
        "get_field_reports_tool",
        "get_audits_tool",
        "get_complaints_tool",
    }


def test_get_project_tool_forwards_project_id(monkeypatch):
    captured = {}

    def fake_get_project(ctx, project_id):
        captured["project_id"] = project_id
        return {}

    monkeypatch.setattr(read_tools, "get_project", fake_get_project)

    tool = _find(build_tools(_ctx()), "get_project_tool")
    tool.invoke({"project_id": 42})

    assert captured["project_id"] == 42


def test_get_personnel_tool_forwards_is_active_default(monkeypatch):
    captured = {}

    def fake_get_personnel(ctx, project_id=None, department=None, is_active=True):
        captured["is_active"] = is_active
        return []

    monkeypatch.setattr(read_tools, "get_personnel", fake_get_personnel)

    tool = _find(build_tools(_ctx()), "get_personnel_tool")
    tool.invoke({})

    assert captured["is_active"] is True


def test_get_incidents_tool_forwards_since_date(monkeypatch):
    import datetime as dt

    captured = {}

    def fake_get_incidents(ctx, project_id=None, since=None, category=None):
        captured["since"] = since
        return []

    monkeypatch.setattr(read_tools, "get_incidents", fake_get_incidents)

    tool = _find(build_tools(_ctx()), "get_incidents_tool")
    tool.invoke({"since": dt.date(2026, 1, 1)})

    assert captured["since"] == dt.date(2026, 1, 1)


def test_get_corrective_actions_tool_forwards_overdue_only(monkeypatch):
    captured = {}

    def fake_get_corrective_actions(ctx, status=None, overdue_only=False):
        captured["overdue_only"] = overdue_only
        return []

    monkeypatch.setattr(read_tools, "get_corrective_actions", fake_get_corrective_actions)

    tool = _find(build_tools(_ctx()), "get_corrective_actions_tool")
    tool.invoke({"overdue_only": True})

    assert captured["overdue_only"] is True


def test_build_tools_returns_fresh_closures_bound_to_different_ctx(monkeypatch):
    """Two different requests must get tools bound to THEIR OWN ctx, never
    a shared/stale one from a previous request."""
    captured = []

    def fake_get_company(ctx):
        captured.append(ctx.user_token)
        return {}

    monkeypatch.setattr(read_tools, "get_company", fake_get_company)

    ctx_a = _ctx()
    ctx_b = ToolContext(user_token="different-token", request_id="req-2", base_url="http://localhost:8000", role="admin")

    _find(build_tools(ctx_a), "get_company_tool").invoke({})
    _find(build_tools(ctx_b), "get_company_tool").invoke({})

    assert captured == ["tok", "different-token"]
