from fastapi import HTTPException
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select

from models.group import Group, GroupMember


def group_to_dict(group):
    return {
        "id": group.id,
        "name": group.name,
        "members": [member.name for member in group.members]
    }


def create_group(data, db: Session):
    group = Group(name=data.name)

    group.members = [
        GroupMember(name=name)
        for name in data.members
    ]

    db.add(group)
    db.commit()
    db.refresh(group)

    return group_to_dict(group)


def get_groups(db: Session):
    statement = select(Group).options(
        selectinload(Group.members)
    )

    groups = db.scalars(statement).all()

    return [group_to_dict(group) for group in groups]


def get_group(group_id: int, db: Session):
    statement = (
        select(Group)
        .options(selectinload(Group.members))
        .where(Group.id == group_id)
    )

    group = db.scalar(statement)

    if group is None:
        raise HTTPException(
            status_code=404,
            detail="Group not found"
        )

    return group_to_dict(group)


def delete_group(group_id: int, db: Session):
    group = db.get(Group, group_id)

    if group is None:
        raise HTTPException(
            status_code=404,
            detail="Group not found"
        )

    db.delete(group)
    db.commit()

    return {
        "message": "Group and related expenses deleted successfully"
    }