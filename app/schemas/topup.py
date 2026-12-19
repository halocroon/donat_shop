from typing import Literal

from pydantic import BaseModel

Platform = Literal["steam", "epic"]


class QuoteOut(BaseModel):
    platform: Platform
    amount: int
    fee: int
    total: int