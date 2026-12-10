import csv

from io import StringIO, BytesIO

from fastapi import HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy import select

from models.transaction import Transaction


HEADERS = [
    "ID",
    "Title",
    "Type",
    "Amount",
    "Currency",
    "Account ID",
    "Category ID",
    "Destination Account ID",
    "Destination Amount",
    "Date",
    "Note"
]


def safe_cell(value):

    if isinstance(value, str):

        if value.lstrip().startswith(("=", "+", "-", "@")):

            return "'" + value

    return value


def get_rows(db, user_id):

    transactions = db.scalars(
        select(Transaction).where(
            Transaction.user_id == user_id
        ).order_by(
            Transaction.transaction_date.desc()
        )
    ).all()

    return [
        [
            transaction.id,
            safe_cell(transaction.title),
            transaction.type,
            str(transaction.amount),
            transaction.currency,
            transaction.account_id,
            transaction.category_id,
            transaction.destination_account_id,
            (
                str(transaction.destination_amount)
                if transaction.destination_amount is not None
                else None
            ),
            transaction.transaction_date.isoformat(),
            safe_cell(transaction.note or "")
        ]
        for transaction in transactions
    ]


def export_csv(db, user_id):

    output = StringIO()

    writer = csv.writer(output)

    writer.writerow(HEADERS)

    writer.writerows(get_rows(db, user_id))

    content = output.getvalue().encode("utf-8-sig")

    return StreamingResponse(
        iter([content]),
        media_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition":
                'attachment; filename="splitgo_transactions.csv"'
        }
    )


def export_excel(db, user_id):

    try:

        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill

    except ImportError:

        raise HTTPException(
            503, "Excel export requires openpyxl"
        )

    workbook = Workbook()

    sheet = workbook.active
    sheet.title = "Transactions"

    sheet.append(HEADERS)

    for row in get_rows(db, user_id):

        sheet.append(row)

    for cell in sheet[1]:

        cell.font = Font(
            bold=True,
            color="FFFFFF"
        )

        cell.fill = PatternFill(
            fill_type="solid",
            fgColor="6333F5"
        )

    sheet.freeze_panes = "A2"

    sheet.auto_filter.ref = sheet.dimensions

    for column in sheet.columns:

        width = max(
            len(str(cell.value or ""))
            for cell in column
        )

        sheet.column_dimensions[
            column[0].column_letter
        ].width = min(width + 4, 50)

    output = BytesIO()

    workbook.save(output)

    output.seek(0)

    return StreamingResponse(
        output,
        media_type=(
            "application/vnd.openxmlformats-officedocument"
            ".spreadsheetml.sheet"
        ),
        headers={
            "Content-Disposition":
                'attachment; filename="splitgo_transactions.xlsx"'
        }
    )