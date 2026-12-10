from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models.user import User

from schemas.travel import (
    TripCreate,
    TripUpdate,
    TripResponse,
    TripExpenseCreate,
    TripExpenseUpdate,
    TripExpenseResponse,
    TripAnalyticsResponse
)

from services import travel_service


router = APIRouter(
    prefix="/travel",
    tags=["Travel Finance"]
)


@router.post("/", response_model=TripResponse, status_code=201)
def create_trip(
    data: TripCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return travel_service.create_trip(
        db, current_user.id, data
    )


@router.get("/", response_model=list[TripResponse])
def get_trips(
    include_archived: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return travel_service.get_trips(
        db, current_user.id, include_archived
    )


@router.get("/{trip_id}", response_model=TripResponse)
def get_trip(
    trip_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return travel_service.get_details(
        db, current_user.id, trip_id
    )


@router.put("/{trip_id}", response_model=TripResponse)
def update_trip(
    trip_id: int,
    data: TripUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return travel_service.update_trip(
        db, current_user.id, trip_id, data
    )


@router.delete("/{trip_id}")
def delete_trip(
    trip_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return travel_service.delete_trip(
        db, current_user.id, trip_id
    )


@router.post(
    "/{trip_id}/expenses",
    response_model=TripExpenseResponse,
    status_code=201
)
def create_expense(
    trip_id: int,
    data: TripExpenseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return travel_service.create_expense(
        db, current_user.id, trip_id, data
    )


@router.get(
    "/{trip_id}/expenses",
    response_model=list[TripExpenseResponse]
)
def get_expenses(
    trip_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return travel_service.get_expenses(
        db, current_user.id, trip_id
    )


@router.put(
    "/{trip_id}/expenses/{expense_id}",
    response_model=TripExpenseResponse
)
def update_expense(
    trip_id: int,
    expense_id: int,
    data: TripExpenseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return travel_service.update_expense(
        db, current_user.id, trip_id, expense_id, data
    )


@router.delete("/{trip_id}/expenses/{expense_id}")
def delete_expense(
    trip_id: int,
    expense_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return travel_service.delete_expense(
        db, current_user.id, trip_id, expense_id
    )


@router.get(
    "/{trip_id}/analytics",
    response_model=TripAnalyticsResponse
)
def get_analytics(
    trip_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return travel_service.get_analytics(
        db, current_user.id, trip_id
    )