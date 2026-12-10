from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from models.group import Group, GroupMember
from models.expense import Expense
from models.expense_split import ExpenseSplit
from models.settlement import Settlement


def group_to_dict(group):

    return {
        "id": group.id,
        "name": group.name,
        "members": [
            member.name
            for member in group.members
        ],
        "member_details": [
            {
                "id": member.id,
                "name": member.name
            }
            for member in group.members
        ]
    }


def create_group(data, db, owner_id):

    names = [
        name.strip()
        for name in data.members
    ]

    if not names or any(not name for name in names):

        raise HTTPException(
            400, "Group members cannot be empty"
        )

    if len(names) != len(set(names)):

        raise HTTPException(
            400, "Member names must be unique"
        )

    group = Group(
        name=data.name,
        owner_id=owner_id
    )

    db.add(group)
    db.flush()

    for name in names:

        member = GroupMember(
            group_id=group.id,
            name=name
        )

        db.add(member)

    db.commit()
    db.refresh(group)

    return group_to_dict(group)


def get_groups(db, owner_id):

    groups = db.scalars(
        select(Group).options(
            selectinload(Group.members)
        ).where(
            Group.owner_id == owner_id
        ).order_by(
            Group.id.desc()
        )
    ).all()

    return [
        group_to_dict(group)
        for group in groups
    ]


def check_group_owner(group_id, db, owner_id):

    group = db.scalar(
        select(Group).options(
            selectinload(Group.members)
        ).where(
            Group.id == group_id
        )
    )

    if group is None:

        raise HTTPException(
            404, "Group not found"
        )

    if group.owner_id != owner_id:

        raise HTTPException(
            403, "You do not have access to this group"
        )

    return group


def get_group(group_id, db, owner_id):

    group = check_group_owner(
        group_id, db, owner_id
    )

    return group_to_dict(group)


def delete_group(group_id, db, owner_id):

    check_group_owner(
        group_id, db, owner_id
    )

    group = db.scalar(
        select(Group).where(
            Group.id == group_id,
            Group.owner_id == owner_id
        ).with_for_update()
    )

    settlements = db.scalars(
        select(Settlement).where(
            Settlement.group_id == group.id
        )
    ).all()

    for settlement in settlements:

        db.delete(settlement)

    expenses = db.scalars(
        select(Expense).where(
            Expense.group_id == group.id
        )
    ).all()

    for expense in expenses:

        splits = db.scalars(
            select(ExpenseSplit).where(
                ExpenseSplit.expense_id == expense.id
            )
        ).all()

        for split in splits:

            db.delete(split)

    db.flush()

    db.delete(group)
    db.commit()

    return {
        "message": "Group deleted"
    }