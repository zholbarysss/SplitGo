from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models.user import User

from schemas.currency import (
    ExchangeRateCreate,
    ExchangeRateResponse,
    CurrencyConvertRequest,
    CurrencyConvertResponse
)

from services import currency_service


router = APIRouter(
    prefix="/currency",
    tags=["Currency Exchange"]
)


@router.post("/rates", response_model=ExchangeRateResponse)
def save_rate(
    data: ExchangeRateCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return currency_service.save_rate(
        db, user.id, data
    )


@router.get("/rates", response_model=list[ExchangeRateResponse])
def get_rates(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return currency_service.get_rates(db, user.id)


@router.delete("/rates/{rate_id}")
def delete_rate(
    rate_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return currency_service.delete_rate(
        db, user.id, rate_id
    )


@router.post("/convert", response_model=CurrencyConvertResponse)
def convert_currency(
    data: CurrencyConvertRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return currency_service.convert(db, user.id, data)