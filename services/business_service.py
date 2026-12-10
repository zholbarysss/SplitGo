from datetime import datetime, timezone
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import select

from models.business import Business
from models.business_partner import BusinessPartner
from models.business_contribution import BusinessContribution
from models.business_transaction import BusinessTransaction
from models.business_distribution import BusinessDistribution
from models.business_payout import BusinessPayout

from services.smart_split_service import allocate_amount


ZERO = Decimal("0")
HUNDRED = Decimal("100")


def get_business(db, user_id, business_id, lock=False):

    statement = select(Business).where(
        Business.id == business_id,
        Business.user_id == user_id
    )

    if lock:
        statement = statement.with_for_update()

    business = db.scalar(statement)

    if business is None:

        raise HTTPException(404, "Business not found")

    return business


def require_active(business):

    if business.status != "active":

        raise HTTPException(400, "Business is archived")


def load_partners(db, business_id):

    return list(
        db.scalars(
            select(BusinessPartner).where(
                BusinessPartner.business_id == business_id
            )
        ).all()
    )


def load_transactions(db, business_id):

    return list(
        db.scalars(
            select(BusinessTransaction).where(
                BusinessTransaction.business_id == business_id
            ).order_by(
                BusinessTransaction.transaction_date.desc()
            )
        ).all()
    )


def load_distributions(db, business_id):

    return list(
        db.scalars(
            select(BusinessDistribution).where(
                BusinessDistribution.business_id == business_id
            )
        ).all()
    )


def load_payouts(db, distribution_id):

    return list(
        db.scalars(
            select(BusinessPayout).where(
                BusinessPayout.distribution_id == distribution_id
            )
        ).all()
    )


def partner_capital(db, partner_id):

    contributions = db.scalars(
        select(BusinessContribution).where(
            BusinessContribution.partner_id == partner_id
        )
    ).all()

    invested = sum(
        (
            item.amount for item in contributions
            if item.type == "investment"
        ),
        ZERO
    )

    withdrawn = sum(
        (
            item.amount for item in contributions
            if item.type == "withdrawal"
        ),
        ZERO
    )

    return invested, withdrawn, invested - withdrawn


def calculate_statistics(db, business_id):

    partners = load_partners(db, business_id)
    transactions = load_transactions(db, business_id)
    distributions = load_distributions(db, business_id)

    capital = sum(
        (
            partner_capital(db, partner.id)[2]
            for partner in partners
        ),
        ZERO
    )

    revenue = sum(
        (
            item.amount for item in transactions
            if item.type == "revenue"
        ),
        ZERO
    )

    expenses = sum(
        (
            item.amount for item in transactions
            if item.type == "expense"
        ),
        ZERO
    )

    profit = revenue - expenses

    distributed = ZERO
    paid = ZERO

    for distribution in distributions:

        if distribution.status != "confirmed":
            continue

        distributed += distribution.amount

        for payout in load_payouts(db, distribution.id):

            if payout.status == "paid":
                paid += payout.amount

    return {
        "total_capital": capital,
        "total_revenue": revenue,
        "total_expenses": expenses,
        "net_profit": profit,
        "distributed_profit": distributed,
        "paid_profit": paid,
        "retained_profit": profit - distributed,
        "cash_balance": capital + profit - paid,
        "partner_count": len(partners)
    }


def business_to_dict(db, business):

    return {
        "id": business.id,
        "user_id": business.user_id,
        "name": business.name,
        "industry": business.industry,
        "description": business.description,
        "currency": business.currency,
        "status": business.status,
        "color": business.color,
        "icon": business.icon,
        "created_at": business.created_at,
        **calculate_statistics(db, business.id)
    }


def create_business(db, user_id, data):

    business = Business(
        user_id=user_id,
        **data.model_dump()
    )

    db.add(business)
    db.commit()
    db.refresh(business)

    return business_to_dict(db, business)


def get_businesses(db, user_id, include_archived=False):

    statement = select(Business).where(
        Business.user_id == user_id
    )

    if not include_archived:

        statement = statement.where(
            Business.status == "active"
        )

    return [
        business_to_dict(db, business)
        for business in db.scalars(statement).all()
    ]


def get_details(db, user_id, business_id):

    return business_to_dict(
        db, get_business(db, user_id, business_id)
    )


def update_business(db, user_id, business_id, data):

    business = get_business(
        db, user_id, business_id, lock=True
    )

    for key, value in data.model_dump(
        exclude_unset=True
    ).items():

        setattr(business, key, value)

    db.commit()
    db.refresh(business)

    return business_to_dict(db, business)


def delete_business(db, user_id, business_id):

    business = get_business(
        db, user_id, business_id, lock=True
    )

    business.status = "archived"

    db.commit()

    return {"message": "Business archived"}


# PARTNERS


def get_partner(db, business_id, partner_id):

    partner = db.scalar(
        select(BusinessPartner).where(
            BusinessPartner.id == partner_id,
            BusinessPartner.business_id == business_id
        )
    )

    if partner is None:

        raise HTTPException(404, "Partner not found")

    return partner


def validate_partner_percentages(
    db, business_id, data, exclude_id=None
):

    partners = [
        partner
        for partner in load_partners(db, business_id)
        if partner.id != exclude_id and partner.is_active
    ]

    ownership = sum(
        (partner.ownership_percentage for partner in partners),
        ZERO
    )

    profit = sum(
        (partner.profit_percentage for partner in partners),
        ZERO
    )

    if data.is_active:

        ownership += data.ownership_percentage
        profit += data.profit_percentage

    if ownership > HUNDRED:

        raise HTTPException(
            400, "Total ownership exceeds 100%"
        )

    if profit > HUNDRED:

        raise HTTPException(
            400, "Total profit percentage exceeds 100%"
        )


def partner_to_dict(db, partner):

    invested, withdrawn, net = partner_capital(
        db, partner.id
    )

    capital = calculate_statistics(
        db, partner.business_id
    )["total_capital"]

    payouts = db.scalars(
        select(BusinessPayout).join(
            BusinessDistribution,
            BusinessDistribution.id
            == BusinessPayout.distribution_id
        ).where(
            BusinessPayout.partner_id == partner.id,
            BusinessDistribution.status == "confirmed"
        )
    ).all()

    paid = sum(
        (
            payout.amount for payout in payouts
            if payout.status == "paid"
        ),
        ZERO
    )

    pending = sum(
        (
            payout.amount for payout in payouts
            if payout.status == "pending"
        ),
        ZERO
    )

    return {
        "id": partner.id,
        "business_id": partner.business_id,
        "name": partner.name,
        "email": partner.email,
        "role": partner.role,
        "ownership_percentage": partner.ownership_percentage,
        "profit_percentage": partner.profit_percentage,
        "is_active": partner.is_active,
        "total_contributions": invested,
        "total_withdrawals": withdrawn,
        "net_contribution": net,
        "contribution_percentage": (
            net / capital * HUNDRED
            if capital > 0 else ZERO
        ),
        "total_profit_received": paid,
        "pending_profit": pending,
        "created_at": partner.created_at
    }


def create_partner(db, user_id, business_id, data):

    business = get_business(
        db, user_id, business_id, lock=True
    )

    require_active(business)

    validate_partner_percentages(db, business.id, data)

    partner = BusinessPartner(
        business_id=business.id,
        **data.model_dump()
    )

    db.add(partner)
    db.commit()
    db.refresh(partner)

    return partner_to_dict(db, partner)


def get_partners(db, user_id, business_id):

    business = get_business(db, user_id, business_id)

    return [
        partner_to_dict(db, partner)
        for partner in load_partners(db, business.id)
    ]


def update_partner(
    db, user_id, business_id, partner_id, data
):

    business = get_business(
        db, user_id, business_id, lock=True
    )

    require_active(business)

    partner = get_partner(db, business.id, partner_id)

    validate_partner_percentages(
        db, business.id, data, partner.id
    )

    for key, value in data.model_dump().items():

        setattr(partner, key, value)

    db.commit()
    db.refresh(partner)

    return partner_to_dict(db, partner)


def delete_partner(db, user_id, business_id, partner_id):

    business = get_business(
        db, user_id, business_id, lock=True
    )

    require_active(business)

    partner = get_partner(db, business.id, partner_id)

    partner.is_active = False

    db.commit()

    return {"message": "Partner deactivated"}


# CONTRIBUTIONS


def contribution_to_dict(contribution, partner):

    return {
        "id": contribution.id,
        "partner_id": partner.id,
        "partner_name": partner.name,
        "type": contribution.type,
        "amount": contribution.amount,
        "note": contribution.note,
        "contribution_date": contribution.contribution_date,
        "created_at": contribution.created_at
    }


def create_contribution(db, user_id, business_id, data):

    business = get_business(
        db, user_id, business_id, lock=True
    )

    require_active(business)

    partner = get_partner(
        db, business.id, data.partner_id
    )

    if not partner.is_active:

        raise HTTPException(400, "Partner is inactive")

    if data.type == "withdrawal":

        _, _, net = partner_capital(db, partner.id)

        stats = calculate_statistics(db, business.id)

        reserved = (
            stats["distributed_profit"] - stats["paid_profit"]
        )

        available_cash = stats["cash_balance"] - reserved

        if data.amount > net:

            raise HTTPException(
                400, "Withdrawal exceeds partner capital"
            )

        if data.amount > available_cash:

            raise HTTPException(
                400, "Insufficient available cash"
            )

    contribution = BusinessContribution(
        **data.model_dump()
    )

    db.add(contribution)
    db.commit()
    db.refresh(contribution)

    return contribution_to_dict(contribution, partner)


def get_contributions(db, user_id, business_id):

    business = get_business(db, user_id, business_id)

    rows = db.execute(
        select(
            BusinessContribution, BusinessPartner
        ).join(
            BusinessPartner,
            BusinessPartner.id == BusinessContribution.partner_id
        ).where(
            BusinessPartner.business_id == business.id
        ).order_by(
            BusinessContribution.contribution_date.desc()
        )
    ).all()

    return [
        contribution_to_dict(contribution, partner)
        for contribution, partner in rows
    ]


# TRANSACTIONS


def get_transaction(db, business_id, transaction_id):

    transaction = db.scalar(
        select(BusinessTransaction).where(
            BusinessTransaction.id == transaction_id,
            BusinessTransaction.business_id == business_id
        )
    )

    if transaction is None:

        raise HTTPException(404, "Transaction not found")

    return transaction


def validate_financial_changes(db, business_id):

    db.flush()

    stats = calculate_statistics(db, business_id)

    reserved = (
        stats["distributed_profit"] - stats["paid_profit"]
    )

    if stats["cash_balance"] < reserved:

        raise HTTPException(
            400, "Insufficient cash for existing obligations"
        )

    if (
        stats["distributed_profit"] > 0
        and stats["net_profit"] < stats["distributed_profit"]
    ):

        raise HTTPException(
            400, "Profit would fall below confirmed distributions"
        )


def create_transaction(db, user_id, business_id, data):

    try:

        business = get_business(
            db, user_id, business_id, lock=True
        )

        require_active(business)

        transaction = BusinessTransaction(
            business_id=business.id,
            **data.model_dump()
        )

        db.add(transaction)

        validate_financial_changes(db, business.id)

        db.commit()
        db.refresh(transaction)

        return transaction

    except Exception:

        db.rollback()
        raise


def get_transactions(db, user_id, business_id):

    business = get_business(db, user_id, business_id)

    return load_transactions(db, business.id)


def update_transaction(
    db, user_id, business_id, transaction_id, data
):

    try:

        business = get_business(
            db, user_id, business_id, lock=True
        )

        require_active(business)

        transaction = get_transaction(
            db, business.id, transaction_id
        )

        for key, value in data.model_dump().items():

            setattr(transaction, key, value)

        validate_financial_changes(db, business.id)

        db.commit()
        db.refresh(transaction)

        return transaction

    except Exception:

        db.rollback()
        raise


def delete_transaction(
    db, user_id, business_id, transaction_id
):

    try:

        business = get_business(
            db, user_id, business_id, lock=True
        )

        require_active(business)

        transaction = get_transaction(
            db, business.id, transaction_id
        )

        db.delete(transaction)

        validate_financial_changes(db, business.id)

        db.commit()

        return {"message": "Transaction deleted"}

    except Exception:

        db.rollback()
        raise


# PROFIT DISTRIBUTION


def get_distribution(db, business_id, distribution_id):

    distribution = db.scalar(
        select(BusinessDistribution).where(
            BusinessDistribution.id == distribution_id,
            BusinessDistribution.business_id == business_id
        )
    )

    if distribution is None:

        raise HTTPException(404, "Distribution not found")

    return distribution


def distribution_to_dict(db, distribution):

    payouts = load_payouts(db, distribution.id)

    result = []

    for payout in payouts:

        partner = db.get(BusinessPartner, payout.partner_id)

        result.append({
            "id": payout.id,
            "distribution_id": payout.distribution_id,
            "partner_id": payout.partner_id,
            "partner_name": partner.name,
            "percentage": payout.percentage,
            "amount": payout.amount,
            "status": payout.status,
            "paid_at": payout.paid_at,
            "created_at": payout.created_at
        })

    return {
        "id": distribution.id,
        "business_id": distribution.business_id,
        "title": distribution.title,
        "amount": distribution.amount,
        "method": distribution.method,
        "status": distribution.status,
        "note": distribution.note,
        "distribution_date": distribution.distribution_date,
        "created_at": distribution.created_at,
        "paid_amount": sum(
            (
                payout.amount for payout in payouts
                if payout.status == "paid"
            ),
            ZERO
        ),
        "pending_amount": sum(
            (
                payout.amount for payout in payouts
                if payout.status == "pending"
            ),
            ZERO
        ),
        "payouts": result
    }


def create_distribution(db, user_id, business_id, data):

    try:

        business = get_business(
            db, user_id, business_id, lock=True
        )

        require_active(business)

        partners = [
            partner
            for partner in load_partners(db, business.id)
            if partner.is_active
        ]

        if not partners:

            raise HTTPException(400, "No active partners")

        if data.method == "equal":

            weights = {
                partner.id: Decimal("1")
                for partner in partners
            }

        elif data.method == "ownership":

            weights = {
                partner.id: partner.ownership_percentage
                for partner in partners
            }

            if sum(weights.values(), ZERO) != HUNDRED:

                raise HTTPException(
                    400, "Ownership must equal 100%"
                )

        elif data.method == "contribution":

            weights = {
                partner.id: partner_capital(db, partner.id)[2]
                for partner in partners
            }

        else:

            weights = {
                share.partner_id: share.percentage
                for share in data.custom_shares
            }

            valid_ids = {
                partner.id for partner in partners
            }

            if not set(weights).issubset(valid_ids):

                raise HTTPException(400, "Invalid partners")

        total_weight = sum(weights.values(), ZERO)

        if total_weight <= 0:

            raise HTTPException(400, "Invalid distribution weights")

        amounts = allocate_amount(data.amount, weights)

        distribution = BusinessDistribution(
            business_id=business.id,
            **data.model_dump(exclude={"custom_shares"})
        )

        db.add(distribution)
        db.flush()

        for partner_id, weight in weights.items():

            payout = BusinessPayout(
                distribution_id=distribution.id,
                partner_id=partner_id,
                percentage=(
                    weight / total_weight * HUNDRED
                ).quantize(Decimal("0.000001")),
                amount=amounts[partner_id]
            )

            db.add(payout)

        db.commit()
        db.refresh(distribution)

        return distribution_to_dict(db, distribution)

    except Exception:

        db.rollback()
        raise


def get_distributions(db, user_id, business_id):

    business = get_business(db, user_id, business_id)

    return [
        distribution_to_dict(db, distribution)
        for distribution in load_distributions(
            db, business.id
        )
    ]


def confirm_distribution(
    db, user_id, business_id, distribution_id
):

    business = get_business(
        db, user_id, business_id, lock=True
    )

    require_active(business)

    distribution = get_distribution(
        db, business.id, distribution_id
    )

    if distribution.status != "draft":

        raise HTTPException(400, "Distribution is not a draft")

    stats = calculate_statistics(db, business.id)

    reserved = (
        stats["distributed_profit"] - stats["paid_profit"]
    )

    if distribution.amount > stats["retained_profit"]:

        raise HTTPException(400, "Insufficient retained profit")

    if distribution.amount > stats["cash_balance"] - reserved:

        raise HTTPException(400, "Insufficient available cash")

    distribution.status = "confirmed"

    db.commit()
    db.refresh(distribution)

    return distribution_to_dict(db, distribution)


def cancel_distribution(
    db, user_id, business_id, distribution_id
):

    business = get_business(
        db, user_id, business_id, lock=True
    )

    require_active(business)

    distribution = get_distribution(
        db, business.id, distribution_id
    )

    payouts = load_payouts(db, distribution.id)

    if any(payout.status == "paid" for payout in payouts):

        raise HTTPException(
            400, "Cannot cancel a distribution with paid payouts"
        )

    distribution.status = "cancelled"

    for payout in payouts:

        payout.status = "cancelled"

    db.commit()

    return distribution_to_dict(db, distribution)


def mark_payout_paid(
    db, user_id, business_id, distribution_id, payout_id
):

    business = get_business(
        db, user_id, business_id, lock=True
    )

    require_active(business)

    distribution = get_distribution(
        db, business.id, distribution_id
    )

    if distribution.status != "confirmed":

        raise HTTPException(400, "Distribution is not confirmed")

    payout = db.scalar(
        select(BusinessPayout).where(
            BusinessPayout.id == payout_id,
            BusinessPayout.distribution_id == distribution.id
        )
    )

    if payout is None:

        raise HTTPException(404, "Payout not found")

    if payout.status != "pending":

        raise HTTPException(400, "Payout is not pending")

    stats = calculate_statistics(db, business.id)

    if payout.amount > stats["cash_balance"]:

        raise HTTPException(400, "Insufficient cash")

    payout.status = "paid"
    payout.paid_at = datetime.now(timezone.utc)

    db.commit()

    return distribution_to_dict(db, distribution)