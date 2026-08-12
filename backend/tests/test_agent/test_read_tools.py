from app.agent.tools import read_tools
from app.agent.tools.context import ToolContext


def _ctx() -> ToolContext:
    return ToolContext(user_token="tok", request_id="req-1", base_url="http://localhost:8000", role="viewer")


def test_get_company_calls_correct_endpoint_with_no_params(monkeypatch):
    captured = {}

    def fake_call_api(ctx, method, path, params=None, **kwargs):
        captured.update(method=method, path=path, params=params)
        return {"id": 1, "name": "SouthernBuild"}

    monkeypatch.setattr(read_tools, "call_api", fake_call_api)

    result = read_tools.get_company(_ctx())

    assert captured["method"] == "GET"
    assert captured["path"] == "/api/company"
    assert result == {"id": 1, "name": "SouthernBuild"}


def test_get_project_builds_path_with_id(monkeypatch):
    captured = {}

    def fake_call_api(ctx, method, path, params=None, **kwargs):
        captured.update(method=method, path=path)
        return {"id": 42, "name": "Meridian Tower Fit-Out"}

    monkeypatch.setattr(read_tools, "call_api", fake_call_api)

    result = read_tools.get_project(_ctx(), project_id=42)

    assert captured["method"] == "GET"
    assert captured["path"] == "/api/projects/42"
    assert result["id"] == 42


def test_get_projects_with_no_filters_omits_them_from_params(monkeypatch):
    captured = {}

    def fake_call_api(ctx, method, path, params=None, **kwargs):
        captured.update(path=path, params=params)
        return []

    monkeypatch.setattr(read_tools, "call_api", fake_call_api)

    read_tools.get_projects(_ctx())

    assert captured["path"] == "/api/projects"
    assert not captured["params"]  # empty dict or None, either is fine


def test_get_projects_with_filters_builds_correct_params(monkeypatch):
    captured = {}

    def fake_call_api(ctx, method, path, params=None, **kwargs):
        captured.update(params=params)
        return []

    monkeypatch.setattr(read_tools, "call_api", fake_call_api)

    read_tools.get_projects(_ctx(), status="active", client_id=7)

    assert captured["params"] == {"status": "active", "client_id": 7}


def test_get_projects_with_only_one_filter_omits_the_other(monkeypatch):
    captured = {}

    def fake_call_api(ctx, method, path, params=None, **kwargs):
        captured.update(params=params)
        return []

    monkeypatch.setattr(read_tools, "call_api", fake_call_api)

    read_tools.get_projects(_ctx(), status="completed")

    assert captured["params"] == {"status": "completed"}
    assert "client_id" not in captured["params"]


def test_get_assets_with_no_args_sends_no_filters(monkeypatch):
    captured = {}

    def fake_call_api(ctx, method, path, params=None, **kwargs):
        captured.update(path=path, params=params)
        return []

    monkeypatch.setattr(read_tools, "call_api", fake_call_api)

    read_tools.get_assets(_ctx())

    assert captured["path"] == "/api/assets"
    assert not captured["params"]


def test_get_assets_with_project_id_and_overdue_flag(monkeypatch):
    captured = {}

    def fake_call_api(ctx, method, path, params=None, **kwargs):
        captured.update(params=params)
        return []

    monkeypatch.setattr(read_tools, "call_api", fake_call_api)

    read_tools.get_assets(_ctx(), project_id=3, inspection_overdue_only=True)

    assert captured["params"]["project_id"] == 3
    assert captured["params"]["inspection_overdue_only"] is True


def _capture(monkeypatch):
    captured = {}

    def fake_call_api(ctx, method, path, params=None, **kwargs):
        captured.update(method=method, path=path, params=params)
        return []

    monkeypatch.setattr(read_tools, "call_api", fake_call_api)
    return captured


def test_get_clients(monkeypatch):
    captured = _capture(monkeypatch)
    read_tools.get_clients(_ctx(), status="active")
    assert captured["path"] == "/api/clients"
    assert captured["params"] == {"status": "active"}


def test_get_personnel_always_sends_is_active(monkeypatch):
    captured = _capture(monkeypatch)
    read_tools.get_personnel(_ctx())
    assert captured["path"] == "/api/personnel"
    assert captured["params"] == {"is_active": True}


def test_get_personnel_with_all_filters(monkeypatch):
    captured = _capture(monkeypatch)
    read_tools.get_personnel(_ctx(), project_id=5, department="HSEQ", is_active=False)
    assert captured["params"] == {"is_active": False, "project_id": 5, "department": "HSEQ"}


def test_get_training_records(monkeypatch):
    captured = _capture(monkeypatch)
    read_tools.get_training_records(_ctx(), employee_id=9, status="expired")
    assert captured["path"] == "/api/training"
    assert captured["params"] == {"employee_id": 9, "status": "expired"}


def test_get_risks_with_review_due_only(monkeypatch):
    captured = _capture(monkeypatch)
    read_tools.get_risks(_ctx(), min_rating="high", review_due_only=True)
    assert captured["path"] == "/api/risks"
    assert captured["params"] == {"min_rating": "high", "review_due_only": True}


def test_get_incidents_serializes_since_date(monkeypatch):
    import datetime as dt

    captured = _capture(monkeypatch)
    read_tools.get_incidents(_ctx(), since=dt.date(2026, 1, 1))
    assert captured["params"] == {"since": "2026-01-01"}


def test_get_corrective_actions_overdue_only(monkeypatch):
    captured = _capture(monkeypatch)
    read_tools.get_corrective_actions(_ctx(), overdue_only=True)
    assert captured["path"] == "/api/actions"
    assert captured["params"] == {"overdue_only": True}


def test_get_suppliers(monkeypatch):
    captured = _capture(monkeypatch)
    read_tools.get_suppliers(_ctx(), min_rating=4.0)
    assert captured["params"] == {"min_rating": 4.0}


def test_get_documents(monkeypatch):
    captured = _capture(monkeypatch)
    read_tools.get_documents(_ctx(), document_type="policy", status="outdated")
    assert captured["path"] == "/api/documents"
    assert captured["params"] == {"document_type": "policy", "status": "outdated"}


def test_get_field_reports(monkeypatch):
    captured = _capture(monkeypatch)
    read_tools.get_field_reports(_ctx(), project_id=2, status="incomplete")
    assert captured["path"] == "/api/field-reports"
    assert captured["params"] == {"project_id": 2, "status": "incomplete"}


def test_get_audits(monkeypatch):
    captured = _capture(monkeypatch)
    read_tools.get_audits(_ctx(), standard="ISO9001")
    assert captured["path"] == "/api/audits"
    assert captured["params"] == {"standard": "ISO9001"}


def test_get_complaints(monkeypatch):
    captured = _capture(monkeypatch)
    read_tools.get_complaints(_ctx(), status="open")
    assert captured["path"] == "/api/complaints"
    assert captured["params"] == {"status": "open"}
