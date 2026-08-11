"""Single source of truth for "what counts as a problem" — shared by the API
(so `status`/`overdue_only` filters are consistent) and the eval scripts (so
"what the API reports" and "what eval expects" can never drift apart).

Every function takes an explicit `as_of` date rather than reading the clock,
so seeding, the API, and eval all agree on what "today" means.
"""

import datetime as dt

COMPLAINT_SLA_DAYS = 14
SUPPLIER_UNDERPERFORMING_MAX_RATING = 2.0


def is_training_expired(expiry_date: dt.date | None, as_of: dt.date) -> bool:
    return expiry_date is not None and expiry_date < as_of


def is_training_expiring_soon(expiry_date: dt.date | None, as_of: dt.date, within_days: int = 30) -> bool:
    if expiry_date is None:
        return False
    return as_of <= expiry_date <= as_of + dt.timedelta(days=within_days)


def is_action_overdue(due_date: dt.date | None, completed_date: dt.date | None, as_of: dt.date) -> bool:
    return completed_date is None and due_date is not None and due_date < as_of


def is_risk_review_due(
    risk_rating: str, last_review_date: dt.date | None, review_frequency_days: int | None, as_of: dt.date
) -> bool:
    if risk_rating not in ("high", "critical"):
        return False
    if last_review_date is None or review_frequency_days is None:
        return True
    return last_review_date + dt.timedelta(days=review_frequency_days) < as_of


def is_asset_inspection_overdue(next_inspection_due: dt.date | None, as_of: dt.date) -> bool:
    return next_inspection_due is not None and next_inspection_due < as_of


def is_document_outdated(next_review_date: dt.date | None, as_of: dt.date) -> bool:
    return next_review_date is not None and next_review_date < as_of


def is_complaint_unresolved(
    status: str, received_date: dt.date, as_of: dt.date, sla_days: int = COMPLAINT_SLA_DAYS
) -> bool:
    return status in ("open", "investigating") and (as_of - received_date).days > sla_days


def is_supplier_underperforming(
    performance_rating: float | None, max_rating: float = SUPPLIER_UNDERPERFORMING_MAX_RATING
) -> bool:
    return performance_rating is not None and performance_rating <= max_rating


def is_field_report_incomplete(status: str) -> bool:
    return status == "incomplete"
