from services.group_service import check_group_owner

from services.settlement_service import (
    calculate_balances as calculate_member_balances
)


def calculate_balances(group_id, db, owner_id):

    group = check_group_owner(
        group_id, db, owner_id
    )

    names, balances = calculate_member_balances(
        db, group.id
    )

    return {
        "group_id": group.id,
        "balances": {
            names[member_id]: float(balance)
            for member_id, balance in balances.items()
        }
    }