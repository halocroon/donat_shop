from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class MessageCreate(BaseModel):
    session_id: int = Field(gt=0)
    text: str = Field(max_length=1000)

    @field_validator("text")
    @classmethod
    def strip_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Сообщение не может быть пустым")
        return value


class SessionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime


class MessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sender: Literal["user", "bot"]
    text: str
    created_at: datetime


class ChatReply(BaseModel):
    user_message: MessageOut
    bot_message: MessageOut


class HistoryOut(BaseModel):
    session_id: int
    messages: list[MessageOut]