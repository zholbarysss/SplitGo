from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models.user import User

from schemas.dashboard import (
    DashboardSummary,
    DashboardAnalyticsResponse,
    DashboardAlert,
    DashboardResponse
)

from services import dashboard_service


router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard Analytics"]
)


@router.get("/", response_model=DashboardResponse)
def get_dashboard(
    date_from: date | None = None,
    date_to: date | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return dashboard_service.get_dashboard(
        db, user.id, date_from, date_to
    )


@router.get("/summary", response_model=DashboardSummary)
def get_summary(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return dashboard_service.get_summary(db, user.id)


@router.get(
    "/analytics",
    response_model=DashboardAnalyticsResponse
)
def get_analytics(
    date_from: date | None = None,
    date_to: date | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return dashboard_service.get_analytics(
        db, user.id, date_from, date_to
    )


@router.get("/alerts", response_model=list[DashboardAlert])
def get_alerts(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return dashboard_service.get_alerts(db, user.id)