from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models.user import User

from schemas.business import (
    BusinessCreate,
    BusinessUpdate,
    BusinessResponse,
    PartnerCreate,
    PartnerUpdate,
    PartnerResponse,
    ContributionCreate,
    ContributionResponse,
    BusinessTransactionCreate,
    BusinessTransactionUpdate,
    BusinessTransactionResponse,
    DistributionCreate,
    DistributionResponse
)

from services import business_service as service


router = APIRouter(
    prefix="/businesses",
    tags=["Business Finance"]
)


@router.post("/", response_model=BusinessResponse, status_code=201)
def create_business(
    data: BusinessCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return service.create_business(db, user.id, data)


@router.get("/", response_model=list[BusinessResponse])
def get_businesses(
    include_archived: bool = False,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return service.get_businesses(
        db, user.id, include_archived
    )


@router.get("/{business_id}", response_model=BusinessResponse)
def get_business(
    business_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return service.get_details(db, user.id, business_id)


@router.patch("/{business_id}", response_model=BusinessResponse)
def update_business(
    business_id: int,
    data: BusinessUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return service.update_business(
        db, user.id, business_id, data
    )


@router.delete("/{business_id}")
def delete_business(
    business_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return service.delete_business(db, user.id, business_id)


@router.post(
    "/{business_id}/partners",
    response_model=PartnerResponse,
    status_code=201
)
def create_partner(
    business_id: int,
    data: PartnerCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return service.create_partner(
        db, user.id, business_id, data
    )


@router.get(
    "/{business_id}/partners",
    response_model=list[PartnerResponse]
)
def get_partners(
    business_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return service.get_partners(db, user.id, business_id)


@router.put(
    "/{business_id}/partners/{partner_id}",
    response_model=PartnerResponse
)
def update_partner(
    business_id: int,
    partner_id: int,
    data: PartnerUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return service.update_partner(
        db, user.id, business_id, partner_id, data
    )


@router.delete("/{business_id}/partners/{partner_id}")
def delete_partner(
    business_id: int,
    partner_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return service.delete_partner(
        db, user.id, business_id, partner_id
    )


@router.post(
    "/{business_id}/contributions",
    response_model=ContributionResponse,
    status_code=201
)
def create_contribution(
    business_id: int,
    data: ContributionCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return service.create_contribution(
        db, user.id, business_id, data
    )


@router.get(
    "/{business_id}/contributions",
    response_model=list[ContributionResponse]
)
def get_contributions(
    business_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return service.get_contributions(
        db, user.id, business_id
    )


@router.post(
    "/{business_id}/transactions",
    response_model=BusinessTransactionResponse,
    status_code=201
)
def create_transaction(
    business_id: int,
    data: BusinessTransactionCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return service.create_transaction(
        db, user.id, business_id, data
    )


@router.get(
    "/{business_id}/transactions",
    response_model=list[BusinessTransactionResponse]
)
def get_transactions(
    business_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return service.get_transactions(
        db, user.id, business_id
    )


@router.put(
    "/{business_id}/transactions/{transaction_id}",
    response_model=BusinessTransactionResponse
)
def update_transaction(
    business_id: int,
    transaction_id: int,
    data: BusinessTransactionUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return service.update_transaction(
        db, user.id, business_id, transaction_id, data
    )


@router.delete("/{business_id}/transactions/{transaction_id}")
def delete_transaction(
    business_id: int,
    transaction_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return service.delete_transaction(
        db, user.id, business_id, transaction_id
    )


@router.post(
    "/{business_id}/distributions",
    response_model=DistributionResponse,
    status_code=201
)
def create_distribution(
    business_id: int,
    data: DistributionCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return service.create_distribution(
        db, user.id, business_id, data
    )


@router.get(
    "/{business_id}/distributions",
    response_model=list[DistributionResponse]
)
def get_distributions(
    business_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return service.get_distributions(
        db, user.id, business_id
    )


@router.post(
    "/{business_id}/distributions/{distribution_id}/confirm",
    response_model=DistributionResponse
)
def confirm_distribution(
    business_id: int,
    distribution_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return service.confirm_distribution(
        db, user.id, business_id, distribution_id
    )


@router.post(
    "/{business_id}/distributions/{distribution_id}/cancel",
    response_model=DistributionResponse
)
def cancel_distribution(
    business_id: int,
    distribution_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return service.cancel_distribution(
        db, user.id, business_id, distribution_id
    )


@router.post(
    "/{business_id}/distributions/{distribution_id}/payouts/{payout_id}/pay",
    response_model=DistributionResponse
)
def mark_payout_paid(
    business_id: int,
    distribution_id: int,
    payout_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return service.mark_payout_paid(
        db, user.id, business_id, distribution_id, payout_id
    )