from fastapi import (
    APIRouter,
    Depends,
    File,
    UploadFile,
    HTTPException
)

from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models.user import User

from schemas.receipt import (
    ReceiptResponse,
    ReceiptTransactionCreate
)

from schemas.transaction import TransactionResponse

from services import receipt_service


router = APIRouter(
    prefix="/receipts",
    tags=["Receipt OCR"]
)


@router.post("/scan", response_model=ReceiptResponse)
def scan_receipt(
    file: UploadFile = File(...),
    user: User = Depends(get_current_user)
):
    try:
        content = file.file.read(
            receipt_service.MAX_FILE_SIZE + 1
        )

        if len(content) > receipt_service.MAX_FILE_SIZE:
            raise HTTPException(
                413, "Maximum file size is 10 MB"
            )

        return receipt_service.scan_receipt(content)

    finally:
        file.file.close()


@router.post(
    "/transactions",
    response_model=TransactionResponse,
    status_code=201
)
def create_transaction(
    data: ReceiptTransactionCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return receipt_service.create_transaction_from_receipt(
        db, user.id, data
    )