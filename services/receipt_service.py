import re

from io import BytesIO
from datetime import datetime, timezone, time
from decimal import Decimal

from fastapi import HTTPException

from schemas.transaction import TransactionCreate

from services import account_service, transaction_service


MAX_FILE_SIZE = 10 * 1024 * 1024
MAX_PIXELS = 20_000_000


def parse_receipt(raw_text):

    lines = [
        line.strip()
        for line in raw_text.splitlines()
        if line.strip()
    ]

    merchant = lines[0][:200] if lines else None

    total = None
    receipt_date = None
    currency = None

    warnings = []

    total_pattern = re.compile(
        r"(?:grand total|amount due|total|итого|"
        r"к оплате|барлығы|celkem|gesamt)"
        r"\s*[:=]?\s*(\d+(?:[.,]\d{2})?)\s*$",
        re.IGNORECASE
    )

    for line in lines:

        if re.search(
            r"\bsubtotal\b|\bsub total\b",
            line,
            re.IGNORECASE
        ):

            continue

        match = total_pattern.search(line)

        if match:

            total = Decimal(
                match.group(1).replace(",", ".")
            )

    date_match = re.search(
        r"\b(\d{2}[./-]\d{2}[./-]\d{4})\b",
        raw_text
    )

    if date_match:

        normalized = (
            date_match.group(1)
            .replace("/", ".")
            .replace("-", ".")
        )

        try:

            receipt_date = datetime.strptime(
                normalized, "%d.%m.%Y"
            ).date()

        except ValueError:

            pass

    if "₸" in raw_text or "KZT" in raw_text.upper():

        currency = "KZT"

    elif "€" in raw_text or "EUR" in raw_text.upper():

        currency = "EUR"

    elif "Kč" in raw_text or "CZK" in raw_text.upper():

        currency = "CZK"

    elif "USD" in raw_text.upper():

        currency = "USD"

    if total is None:

        warnings.append("Total amount could not be detected.")

    if receipt_date is None:

        warnings.append("Receipt date could not be detected.")

    if currency is None:

        warnings.append("Currency could not be detected.")

    return {
        "merchant": merchant,
        "receipt_date": receipt_date,
        "currency": currency,
        "subtotal": None,
        "tax": None,
        "total_amount": total,
        "suggested_category": None,
        "items": [],
        "raw_text": raw_text,
        "confidence": None,
        "requires_review": True,
        "warnings": warnings
    }


def scan_receipt(content):

    if not content:

        raise HTTPException(400, "Empty receipt file")

    if len(content) > MAX_FILE_SIZE:

        raise HTTPException(413, "Maximum file size is 10 MB")

    try:

        from PIL import Image, ImageOps
        import pytesseract

    except ImportError:

        raise HTTPException(
            503, "OCR dependencies are not installed"
        )

    try:

        with Image.open(BytesIO(content)) as image:

            if image.format not in {"JPEG", "PNG", "WEBP"}:

                raise HTTPException(
                    400, "Unsupported image format"
                )

            if image.width * image.height > MAX_PIXELS:

                raise HTTPException(413, "Image is too large")

            image = ImageOps.exif_transpose(image)

            image = ImageOps.grayscale(image)

            image = ImageOps.autocontrast(image)

            raw_text = pytesseract.image_to_string(
                image,
                lang="eng",
                timeout=20
            )

    except HTTPException:

        raise

    except pytesseract.TesseractNotFoundError:

        raise HTTPException(
            503, "Tesseract OCR is not installed"
        )

    except Exception:

        raise HTTPException(
            422, "Unable to process receipt image"
        )

    return parse_receipt(raw_text)


def create_transaction_from_receipt(db, user_id, data):

    account = account_service.get_account(
        db, user_id, data.account_id
    )

    if account.currency != data.currency:

        raise HTTPException(
            400, "Receipt currency must match account currency"
        )

    transaction_data = TransactionCreate(
        account_id=data.account_id,
        category_id=data.category_id,
        title=data.title,
        type="expense",
        amount=data.amount,
        note=data.note,
        transaction_date=datetime.combine(
            data.receipt_date,
            time.min,
            tzinfo=timezone.utc
        )
    )

    return transaction_service.create_transaction(
        db, user_id, transaction_data
    )