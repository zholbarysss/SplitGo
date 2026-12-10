from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models.user import User

from schemas.group import (
    GroupCreate,
    GroupResponse
)

from services import group_service


router = APIRouter(
    prefix="/groups",
    tags=["Groups"]
)


@router.post(
    "/",
    response_model=GroupResponse,
    status_code=201
)
def create_group(
    data: GroupCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return group_service.create_group(
        data, db, user.id
    )


@router.get(
    "/",
    response_model=list[GroupResponse]
)
def get_groups(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return group_service.get_groups(
        db, user.id
    )


@router.get(
    "/{group_id}",
    response_model=GroupResponse
)
def get_group(
    group_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return group_service.get_group(
        group_id, db, user.id
    )


@router.delete("/{group_id}")
def delete_group(
    group_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return group_service.delete_group(
        group_id, db, user.id
    )