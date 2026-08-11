import datetime as dt
from decimal import Decimal

from app.schemas.base import ORMModel


class SupplierOut(ORMModel):
    id: int
    name: str
    category: str | None
    abn: str | None
    contract_start: dt.date | None
    contract_end: dt.date | None
    performance_rating: Decimal | None
    last_evaluation_date: dt.date | None
    status: str
