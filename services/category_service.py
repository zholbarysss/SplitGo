from fastapi import HTTPException

from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from models.category import Category
from models.budget import Budget

from schemas.category import (
    CategoryCreate,
    CategoryUpdate
)


DEFAULT_CATEGORIES = [
    ("Food", "expense", "utensils", "#F97316"),
    ("Transport", "expense", "car", "#3B82F6"),
    ("Shopping", "expense", "shopping-bag", "#EC4899"),
    ("Travel", "expense", "plane", "#06B6D4"),
    ("Education", "expense", "graduation-cap", "#8B5CF6"),
    ("Entertainment", "expense", "gamepad", "#A855F7"),
    ("Housing", "expense", "home", "#64748B"),
    ("Health", "expense", "heart", "#EF4444"),
    ("Subscriptions", "expense", "repeat", "#6366F1"),
    ("Other", "expense", "tag", "#94A3B8"),

    ("Salary", "income", "wallet", "#22C55E"),
    ("Scholarship", "income", "graduation-cap", "#10B981"),
    ("Freelance", "income", "laptop", "#14B8A6"),
    ("Business", "income", "briefcase", "#3B82F6"),
    ("Investments", "income", "trending-up", "#8B5CF6"),
    ("Gifts", "income", "gift", "#EC4899"),
    ("Other Income", "income", "plus-circle", "#64748B")
]


def get_category(
    db: Session,
    user_id: int,
    category_id: int,
    lock: bool = False
):

    statement = select(Category).where(
        Category.id == category_id,
        Category.user_id == user_id
    )

    if lock:
        statement = statement.with_for_update()

    category = db.scalar(statement)

    if category is None:

        raise HTTPException(
            status_code=404,
            detail="Category not found"
        )

    return category


def get_categories(
    db: Session,
    user_id: int,
    category_type: str | None = None
):

    statement = select(Category).where(
        Category.user_id == user_id
    )

    if category_type is not None:

        statement = statement.where(
            Category.type == category_type
        )

    statement = statement.order_by(
        Category.type,
        Category.name
    )

    return list(
        db.scalars(statement).all()
    )


def create_category(
    db: Session,
    user_id: int,
    data: CategoryCreate
):

    category = Category(
        user_id=user_id,
        **data.model_dump()
    )

    db.add(category)

    try:

        db.commit()
        db.refresh(category)

    except IntegrityError:

        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Category already exists"
        )

    return category


def update_category(
    db: Session,
    user_id: int,
    category_id: int,
    data: CategoryUpdate
):

    category = get_category(
        db, user_id, category_id, lock=True
    )

    changes = data.model_dump(
        exclude_unset=True
    )

    for key, value in changes.items():

        setattr(category, key, value)

    try:

        db.commit()
        db.refresh(category)

    except IntegrityError:

        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Category already exists"
        )

    return category


def delete_category(
    db: Session,
    user_id: int,
    category_id: int
):

    category = get_category(
        db, user_id, category_id, lock=True
    )

    budget_id = db.scalar(
        select(Budget.id)
        .where(
            Budget.category_id == category.id
        )
        .limit(1)
    )

    if budget_id is not None:

        raise HTTPException(
            status_code=409,
            detail="Category is used by a budget"
        )

    try:

        db.delete(category)
        db.commit()

    except IntegrityError:

        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Category is currently in use"
        )

    return {
        "message": "Category deleted successfully"
    }


def seed_default_categories(
    db: Session,
    user_id: int
):

    existing = get_categories(
        db, user_id
    )

    existing_keys = {
        (category.name, category.type)
        for category in existing
    }

    for name, category_type, icon, color in DEFAULT_CATEGORIES:

        if (name, category_type) not in existing_keys:

            db.add(
                Category(
                    user_id=user_id,
                    name=name,
                    type=category_type,
                    icon=icon,
                    color=color
                )
            )

    try:

        db.commit()

    except IntegrityError:

        db.rollback()

    return get_categories(
        db, user_id
    )