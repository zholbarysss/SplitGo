from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models.user import User

from schemas.settlement import (
    SettlementCreate,
    SettlementResponse,
    SettlementPlanResponse
)

from services import settlement_service


router = APIRouter(
    prefix="/settlements",
    tags=["Smart Debt Settlement"]
)


@router.get(
    "/groups/{group_id}/plan",
    response_model=SettlementPlanResponse
)
def get_plan(
    group_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return settlement_service.get_plan(
        db, current_user.id, group_id
    )


@router.post(
    "/",
    response_model=SettlementResponse,
    status_code=201
)
def create_settlement(
    data: SettlementCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return settlement_service.create_settlement(
        db, current_user.id, data
    )


@router.get(
    "/groups/{group_id}",
    response_model=list[SettlementResponse]
)
def get_settlements(
    group_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return settlement_service.get_settlements(
        db, current_user.id, group_id
    )


@router.delete("/groups/{group_id}/{settlement_id}")
def delete_settlement(
    group_id: int,
    settlement_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return settlement_service.delete_settlement(
        db, current_user.id, group_id, settlement_id
    )