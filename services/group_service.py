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


def create_group(data, db: Session, owner_id: int):
    group = Group(
        name=data.name,
        owner_id=owner_id
    )

    group.members = [
        GroupMember(name=name)
        for name in data.members
    ]

    db.add(group)
    db.commit()
    db.refresh(group)

    return group_to_dict(group)


def get_groups(db: Session, owner_id: int):
    statement = (
        select(Group)
        .options(selectinload(Group.members))
        .where(Group.owner_id == owner_id)
    )

    groups = db.scalars(statement).all()

    return [group_to_dict(group) for group in groups]


def check_group_owner(group_id: int, db: Session, owner_id: int):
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

    if group.owner_id != owner_id:
        raise HTTPException(
            status_code=403,
            detail="You do not have access to this group"
        )

    return group


def get_group(group_id: int, db: Session, owner_id: int):
    group = check_group_owner(group_id, db, owner_id)

    return group_to_dict(group)


def delete_group(group_id: int, db: Session, owner_id: int):
    group = check_group_owner(group_id, db, owner_id)

    db.delete(group)
    db.commit()

    return {
        "message": "Group and related expenses deleted successfully"
    }