"""These counts must equal the ground-truth planted-problem counts exactly —
any drift means a generator introduced accidental (non-planted) noise. See
data/seed/problems/inject_problems.py for what's deliberately planted.
"""


def test_overdue_actions_filter_matches_ground_truth(client, auth_headers):
    response = client.get("/api/actions", params={"overdue_only": True}, headers=auth_headers("viewer"))
    assert response.status_code == 200
    assert len(response.json()) == 3


def test_overdue_asset_inspections_filter_matches_ground_truth(client, auth_headers):
    response = client.get("/api/assets", params={"inspection_overdue_only": True}, headers=auth_headers("viewer"))
    assert response.status_code == 200
    assert len(response.json()) == 4


def test_risk_review_due_filter_matches_ground_truth(client, auth_headers):
    response = client.get("/api/risks", params={"review_due_only": True}, headers=auth_headers("viewer"))
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_expired_training_filter_matches_ground_truth(client, auth_headers):
    response = client.get("/api/training", params={"status": "expired"}, headers=auth_headers("viewer"))
    assert response.status_code == 200
    assert len(response.json()) == 5
