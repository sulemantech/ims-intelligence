import datetime as dt

from app.schemas.base import ORMModel


class AssetOut(ORMModel):
    id: int
    project_id: int | None
    asset_tag: str
    name: str
    category: str | None
    location: str | None
    last_inspection_date: dt.date | None
    inspection_frequency_days: int | None
    next_inspection_due: dt.date | None
    status: str
    responsible_id: int | None
