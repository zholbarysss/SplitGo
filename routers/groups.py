from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from database import get_db
from schemas.group import GroupCreate, GroupResponse
from services import group_service

router = APIRouter(prefix="/groups", tags=["Groups"])


@router.post(
    "/",
    response_model=GroupResponse,
    status_code=status.HTTP_201_CREATED
)
def create_group(data: GroupCreate, db: Session = Depends(get_db)):
    return group_service.create_group(data, db)


@router.get("/", response_model=list[GroupResponse])
def get_groups(db: Session = Depends(get_db)):
    return group_service.get_groups(db)


@router.get("/{group_id}", response_model=GroupResponse)
def get_group(group_id: int, db: Session = Depends(get_db)):
    return group_service.get_group(group_id, db)


@router.delete("/{group_id}")
def delete_group(group_id: int, db: Session = Depends(get_db)):
    return group_service.delete_group(group_id, db)