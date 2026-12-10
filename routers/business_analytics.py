from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models.user import User

from schemas.business import BusinessAnalyticsResponse
from services import business_analytics_service


router = APIRouter(
    prefix="/business-analytics",
    tags=["Business Analytics"]
)


@router.get(
    "/{business_id}",
    response_model=BusinessAnalyticsResponse
)
def get_analytics(
    business_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return business_analytics_service.get_analytics(
        db, user.id, business_id
    )