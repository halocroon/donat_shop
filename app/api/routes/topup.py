from fastapi import APIRouter, Query

from app.core.pricing import MAX_TOPUP, MIN_TOPUP, calc_fee
from app.schemas.topup import Platform, QuoteOut

router = APIRouter(prefix="/topup", tags=["topup"])


@router.get("/quote", response_model=QuoteOut)
async def quote(
    platform: Platform,
    amount: int = Query(ge=MIN_TOPUP, le=MAX_TOPUP),
) -> QuoteOut:
    fee = calc_fee(amount)
    return QuoteOut(platform=platform, amount=amount, fee=fee, total=amount + fee)