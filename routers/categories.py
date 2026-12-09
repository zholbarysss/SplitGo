from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models.user import User

from schemas.category import (
    CategoryCreate,
    CategoryUpdate,
    CategoryResponse,
    CategoryType
)

from services import category_service


router = APIRouter(
    prefix="/categories",
    tags=["Categories"]
)


@router.post(
    "/",
    response_model=CategoryResponse,
    status_code=201
)
def create_category(
    data: CategoryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return category_service.create_category(
        db,
        current_user.id,
        data
    )


@router.get(
    "/",
    response_model=list[CategoryResponse]
)
def get_categories(
    category_type: CategoryType | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return category_service.get_categories(
        db,
        current_user.id,
        category_type
    )


@router.post(
    "/seed",
    response_model=list[CategoryResponse]
)
def seed_categories(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return category_service.seed_default_categories(
        db,
        current_user.id
    )


@router.get(
    "/{category_id}",
    response_model=CategoryResponse
)
def get_category(
    category_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return category_service.get_category(
        db,
        current_user.id,
        category_id
    )


@router.patch(
    "/{category_id}",
    response_model=CategoryResponse
)
def update_category(
    category_id: int,
    data: CategoryUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return category_service.update_category(
        db,
        current_user.id,
        category_id,
        data
    )


@router.delete("/{category_id}")
def delete_category(
    category_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return category_service.delete_category(
        db,
        current_user.id,
        category_id
    )