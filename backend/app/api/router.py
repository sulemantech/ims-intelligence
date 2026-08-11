from fastapi import APIRouter

from app.api.routers import (
    actions,
    assets,
    audits,
    auth,
    clients,
    company,
    complaints,
    documents,
    field_reports,
    incidents,
    personnel,
    projects,
    risks,
    suppliers,
    training,
)

api_router = APIRouter()
for module in (
    auth,
    company,
    clients,
    projects,
    personnel,
    training,
    risks,
    incidents,
    actions,
    assets,
    suppliers,
    documents,
    field_reports,
    audits,
    complaints,
):
    api_router.include_router(module.router)
