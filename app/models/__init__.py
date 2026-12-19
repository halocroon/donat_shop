from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


from app.models.users import User
from app.models.products import Product, REFUNDABLE_SECTIONS
from app.models.chat import ChatSession, Message