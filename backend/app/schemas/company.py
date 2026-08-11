import datetime as dt

from app.schemas.base import ORMModel


class CompanyOut(ORMModel):
    id: int
    name: str
    abn: str | None
    industry: str | None
    employee_count: int | None
    founded_date: dt.date | None


class ClientOut(ORMModel):
    id: int
    name: str
    contact_email: str | None
    contract_start: dt.date | None
    contract_end: dt.date | None
    status: str
