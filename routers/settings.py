from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models.user import User

from schemas.user_settings import (
    UserSettingsUpdate,
    UserSettingsResponse
)

from services import settings_service


router = APIRouter(
    prefix="/settings",
    tags=["Settings"]
)


@router.get("/", response_model=UserSettingsResponse)
def get_settings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return settings_service.get_settings(
        db,
        current_user.id
    )


@router.put("/", response_model=UserSettingsResponse)
def update_settings(
    data: UserSettingsUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return settings_service.update_settings(
        db,
        current_user.id,
        data
    )