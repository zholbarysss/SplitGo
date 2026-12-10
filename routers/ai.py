from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models.user import User

from schemas.ai import (
    AIChatRequest,
    AIChatResponse,
    AIInsightsResponse
)

from services import ai_service


router = APIRouter(
    prefix="/ai",
    tags=["AI Assistant"]
)


@router.post("/chat", response_model=AIChatResponse)
def chat(
    data: AIChatRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return ai_service.chat(db, user.id, data)


@router.get("/insights", response_model=AIInsightsResponse)
def get_insights(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return ai_service.get_insights(db, user.id)