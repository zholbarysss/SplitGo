from decimal import Decimal
from collections import defaultdict

from services.business_service import (
    get_business,
    calculate_statistics,
    load_transactions,
    load_partners,
    partner_to_dict
)


ZERO = Decimal("0")


def get_analytics(db, user_id, business_id):

    business = get_business(db, user_id, business_id)

    stats = calculate_statistics(db, business.id)

    revenue_categories = defaultdict(lambda: ZERO)
    expense_categories = defaultdict(lambda: ZERO)

    months = defaultdict(
        lambda: {
            "revenue": ZERO,
            "expenses": ZERO
        }
    )

    for transaction in load_transactions(db, business.id):

        month = transaction.transaction_date.strftime("%Y-%m")

        if transaction.type == "revenue":

            revenue_categories[
                transaction.category
            ] += transaction.amount

            months[month]["revenue"] += transaction.amount

        else:

            expense_categories[
                transaction.category
            ] += transaction.amount

            months[month]["expenses"] += transaction.amount

    monthly = [
        {
            "month": month,
            "revenue": values["revenue"],
            "expenses": values["expenses"],
            "profit": values["revenue"] - values["expenses"]
        }
        for month, values in sorted(months.items())
    ]

    partners = []

    for partner in load_partners(db, business.id):

        data = partner_to_dict(db, partner)

        invested = data["total_contributions"]

        received = data["total_profit_received"]

        partners.append({
            "partner_id": partner.id,
            "partner_name": partner.name,
            "net_contribution": data["net_contribution"],
            "ownership_percentage": partner.ownership_percentage,
            "contribution_percentage": data["contribution_percentage"],
            "profit_received": received,
            "roi": (
                round(float(received / invested * 100), 2)
                if invested > 0 else None
            )
        })

    capital = stats["total_capital"]
    revenue = stats["total_revenue"]
    profit = stats["net_profit"]

    return {
        "business_id": business.id,
        "currency": business.currency,
        **stats,
        "profit_margin": (
            round(float(profit / revenue * 100), 2)
            if revenue > 0 else None
        ),
        "roi": (
            round(float(profit / capital * 100), 2)
            if capital > 0 else None
        ),
        "expenses_by_category": dict(expense_categories),
        "revenue_by_category": dict(revenue_categories),
        "monthly_analytics": monthly,
        "partners": partners
    }