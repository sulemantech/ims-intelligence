"""Sanity check that every entry in data/seed/ground_truth.yaml still points at
a real row carrying that planted_problem_code. Run after `seed_data.py`.
"""

import pathlib

import yaml
from sqlalchemy import text

from app.db.session import SessionLocal

GROUND_TRUTH_PATH = pathlib.Path(__file__).parents[3] / "data" / "seed" / "ground_truth.yaml"


def test_ground_truth_file_exists() -> None:
    assert GROUND_TRUTH_PATH.exists(), "Run `python -m data.seed.seed_data` before this test."


def test_every_planted_problem_matches_a_real_row() -> None:
    payload = yaml.safe_load(GROUND_TRUTH_PATH.read_text(encoding="utf-8"))
    session = SessionLocal()
    try:
        for problem in payload["problems"]:
            row = session.execute(
                text(f"SELECT 1 FROM {problem['table']} WHERE id = :id AND planted_problem_code = :code"),
                {"id": problem["record_id"], "code": problem["problem_code"]},
            ).first()
            assert row is not None, f"Missing/mismatched row for planted problem {problem['problem_code']}"
    finally:
        session.close()


def test_problem_count_matches_spec() -> None:
    payload = yaml.safe_load(GROUND_TRUTH_PATH.read_text(encoding="utf-8"))
    assert payload["problem_count"] == len(payload["problems"])
    assert payload["problem_count"] >= 15
