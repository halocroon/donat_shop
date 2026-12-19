from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.models import Base

REFUNDABLE_SECTIONS = {"accounts"}


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    section: Mapped[str] = mapped_column(String(20), index=True)  
    game: Mapped[str] = mapped_column(String(64), index=True)
    title: Mapped[str] = mapped_column(String(128))
    description: Mapped[str] = mapped_column(String(255), default="")
    price: Mapped[int]  # в рублях
    is_refundable: Mapped[bool] = mapped_column(default=False)
    stock: Mapped[int] = mapped_column(default=100)
