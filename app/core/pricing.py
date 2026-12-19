COMMISSION_PERCENT = 10
MIN_TOPUP = 100
MAX_TOPUP = 15000


def calc_fee(amount: int) -> int:
    return (amount * COMMISSION_PERCENT + 99) // 100