from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Section = Literal["donate", "games", "accounts", "subs"]


class ProductCreate(BaseModel):
    section: Section
    game: str = Field(min_length=1, max_length=64)
    title: str = Field(min_length=1, max_length=128)
    description: str = Field(default="", max_length=255)
    price: int = Field(gt=0)
    stock: int = Field(default=100, ge=0)


class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    section: Section
    game: str
    title: str
    description: str
    price: int
    is_refundable: bool
    stock: int