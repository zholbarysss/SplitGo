from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models.user import User

from schemas.subscription import (
    SubscriptionCreate,
    SubscriptionUpdate,
    SubscriptionResponse
)

from services import subscription_service


router = APIRouter(
    prefix="/subscriptions",
    tags=["Subscriptions"]
)


@router.post(
    "/",
    response_model=SubscriptionResponse,
    status_code=201
)
def create(
    data: SubscriptionCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return subscription_service.create_subscription(
        db, user.id, data
    )


@router.get("/", response_model=list[SubscriptionResponse])
def get_all(
    include_inactive: bool = False,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return subscription_service.get_subscriptions(
        db, user.id, include_inactive
    )


@router.get("/summary")
def summary(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return subscription_service.get_summary(
        db, user.id
    )


@router.get(
    "/{subscription_id}",
    response_model=SubscriptionResponse
)
def get_one(
    subscription_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return subscription_service.get_details(
        db, user.id, subscription_id
    )


@router.put(
    "/{subscription_id}",
    response_model=SubscriptionResponse
)
def update(
    subscription_id: int,
    data: SubscriptionUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return subscription_service.update_subscription(
        db, user.id, subscription_id, data
    )


@router.post(
    "/{subscription_id}/pay",
    response_model=SubscriptionResponse
)
def mark_paid(
    subscription_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return subscription_service.mark_paid(
        db, user.id, subscription_id
    )


@router.delete("/{subscription_id}")
def delete(
    subscription_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return subscription_service.delete_subscription(
        db, user.id, subscription_id
    )