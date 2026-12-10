from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models.user import User

from services import export_service


router = APIRouter(
    prefix="/export",
    tags=["Data Export"]
)


@router.get("/csv")
def export_csv(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return export_service.export_csv(db, user.id)


@router.get("/excel")
def export_excel(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return export_service.export_excel(db, user.id)