from decimal import Decimal, ROUND_DOWN, localcontext
from fastapi import HTTPException

ZERO = Decimal("0")
CENT = Decimal("0.01")

def allocate_amount(amount, weights):

    with localcontext() as context:

        context.prec = 64

        total_weight = sum(weights.values(), ZERO)

        if total_weight <= 0:

            raise HTTPException(400, "Invalid weights")

        raw = {
            key: amount * weight / total_weight
            for key, weight in weights.items()
        }

        result = {
            key: value.quantize(CENT, rounding=ROUND_DOWN)
            for key, value in raw.items()
        }

        remaining = int(
            (amount - sum(result.values(), ZERO)) / CENT
        )

        ordered = sorted(
            raw,
            key=lambda key: (
                -(raw[key] - result[key]), key
            )
        )

        for key in ordered[:remaining]:

            result[key] += CENT

        return result


