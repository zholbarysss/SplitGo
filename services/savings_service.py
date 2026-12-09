from datetime import datetime, timezone
from decimal import Decimal

from fastapi import HTTPException

from sqlalchemy import select, func, case
from sqlalchemy.orm import Session

from models.savings_goal import SavingsGoal
from models.savings_contribution import SavingsContribution

from schemas.savings_goal import (
    SavingsGoalCreate,
    SavingsGoalUpdate,
    SavingsContributionCreate
)


MAX_AMOUNT = Decimal("9999999999999999.99")


def get_goal(
    db: Session,
    user_id: int,
    goal_id: int,
    lock: bool = False
):

    statement = select(SavingsGoal).where(
        SavingsGoal.id == goal_id,
        SavingsGoal.user_id == user_id
    )

    if lock:
        statement = statement.with_for_update()

    goal = db.scalar(statement)

    if goal is None:

        raise HTTPException(
            status_code=404,
            detail="Savings goal not found"
        )

    return goal


def calculate_saved(
    db: Session,
    goal_id: int
):

    statement = select(
        func.coalesce(
            func.sum(
                case(
                    (
                        SavingsContribution.type == "deposit",
                        SavingsContribution.amount
                    ),
                    else_=-SavingsContribution.amount
                )
            ),
            0
        )
    ).where(
        SavingsContribution.goal_id == goal_id
    )

    return Decimal(db.scalar(statement))


def update_goal_status(
    goal: SavingsGoal,
    saved: Decimal
):

    if goal.status == "archived":
        return

    if saved >= goal.target_amount:
        goal.status = "completed"

    else:
        goal.status = "active"


def goal_to_dict(
    db: Session,
    goal: SavingsGoal
):

    saved = calculate_saved(
        db, goal.id
    )

    remaining = max(
        goal.target_amount - saved,
        Decimal("0.00")
    )

    progress = round(
        float(saved / goal.target_amount * 100),
        2
    )

    days_remaining = None

    if goal.deadline is not None:

        today = datetime.now(timezone.utc).date()

        days_remaining = (
            goal.deadline - today
        ).days

    return {
        "id": goal.id,
        "user_id": goal.user_id,
        "name": goal.name,
        "description": goal.description,
        "target_amount": goal.target_amount,
        "saved_amount": saved,
        "remaining_amount": remaining,
        "currency": goal.currency,
        "deadline": goal.deadline,
        "color": goal.color,
        "icon": goal.icon,
        "status": goal.status,
        "progress": progress,
        "days_remaining": days_remaining,
        "created_at": goal.created_at
    }


def create_goal(
    db: Session,
    user_id: int,
    data: SavingsGoalCreate
):

    goal = SavingsGoal(
        user_id=user_id,
        **data.model_dump()
    )

    db.add(goal)
    db.commit()
    db.refresh(goal)

    return goal_to_dict(db, goal)


def get_goals(
    db: Session,
    user_id: int,
    include_archived: bool = False
):

    statement = select(SavingsGoal).where(
        SavingsGoal.user_id == user_id
    )

    if not include_archived:

        statement = statement.where(
            SavingsGoal.status != "archived"
        )

    statement = statement.order_by(
        SavingsGoal.created_at.desc()
    )

    goals = db.scalars(statement).all()

    return [
        goal_to_dict(db, goal)
        for goal in goals
    ]


def get_goal_details(
    db: Session,
    user_id: int,
    goal_id: int
):

    goal = get_goal(
        db, user_id, goal_id
    )

    return goal_to_dict(db, goal)


def update_goal(
    db: Session,
    user_id: int,
    goal_id: int,
    data: SavingsGoalUpdate
):

    goal = get_goal(
        db, user_id, goal_id, lock=True
    )

    changes = data.model_dump(
        exclude_unset=True
    )

    is_archived = changes.pop(
        "is_archived", None
    )

    for key, value in changes.items():

        setattr(goal, key, value)

    if is_archived is True:
        goal.status = "archived"

    elif is_archived is False:
        goal.status = "active"

    saved = calculate_saved(
        db, goal.id
    )

    update_goal_status(goal, saved)

    db.commit()
    db.refresh(goal)

    return goal_to_dict(db, goal)


def delete_goal(
    db: Session,
    user_id: int,
    goal_id: int
):

    goal = get_goal(
        db, user_id, goal_id, lock=True
    )

    contribution_id = db.scalar(
        select(SavingsContribution.id)
        .where(
            SavingsContribution.goal_id == goal.id
        )
        .limit(1)
    )

    if contribution_id is not None:

        goal.status = "archived"

        db.commit()

        return {
            "message": "Savings goal archived successfully",
            "archived": True
        }

    db.delete(goal)
    db.commit()

    return {
        "message": "Savings goal deleted successfully",
        "archived": False
    }


def create_contribution(
    db: Session,
    user_id: int,
    goal_id: int,
    data: SavingsContributionCreate
):

    try:

        goal = get_goal(
            db, user_id, goal_id, lock=True
        )

        if goal.status == "archived":

            raise HTTPException(
                status_code=400,
                detail="Savings goal is archived"
            )

        saved = calculate_saved(
            db, goal.id
        )

        if data.type == "deposit":

            new_saved = saved + data.amount

        else:

            if data.amount > saved:

                raise HTTPException(
                    status_code=400,
                    detail="Insufficient savings balance"
                )

            new_saved = saved - data.amount

        if new_saved > MAX_AMOUNT:

            raise HTTPException(
                status_code=400,
                detail="Savings balance exceeds supported range"
            )

        contribution = SavingsContribution(
            goal_id=goal.id,
            **data.model_dump()
        )

        db.add(contribution)

        update_goal_status(
            goal, new_saved
        )

        db.commit()
        db.refresh(contribution)

        return contribution

    except Exception:

        db.rollback()
        raise


def get_contributions(
    db: Session,
    user_id: int,
    goal_id: int
):

    goal = get_goal(
        db, user_id, goal_id
    )

    statement = select(
        SavingsContribution
    ).where(
        SavingsContribution.goal_id == goal.id
    ).order_by(
        SavingsContribution.contribution_date.desc(),
        SavingsContribution.id.desc()
    )

    return list(
        db.scalars(statement).all()
    )


def delete_contribution(
    db: Session,
    user_id: int,
    goal_id: int,
    contribution_id: int
):

    try:

        goal = get_goal(
            db, user_id, goal_id, lock=True
        )

        if goal.status == "archived":

            raise HTTPException(
                status_code=400,
                detail="Savings goal is archived"
            )

        contribution = db.scalar(
            select(SavingsContribution).where(
                SavingsContribution.id == contribution_id,
                SavingsContribution.goal_id == goal.id
            )
        )

        if contribution is None:

            raise HTTPException(
                status_code=404,
                detail="Contribution not found"
            )

        saved = calculate_saved(
            db, goal.id
        )

        if contribution.type == "deposit":

            new_saved = saved - contribution.amount

        else:

            new_saved = saved + contribution.amount

        if new_saved < 0:

            raise HTTPException(
                status_code=400,
                detail="Cannot delete contribution because savings would become negative"
            )

        if new_saved > MAX_AMOUNT:

            raise HTTPException(
                status_code=400,
                detail="Savings balance exceeds supported range"
            )

        db.delete(contribution)

        update_goal_status(
            goal, new_saved
        )

        db.commit()

        return {
            "message": "Contribution deleted successfully"
        }

    except Exception:

        db.rollback()
        raise