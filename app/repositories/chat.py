from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import ChatSession, Message


def create_session(db: Session, user_id: int) -> ChatSession:
    session = ChatSession(user_id=user_id)
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


def get_session(db: Session, session_id: int) -> ChatSession | None:
    return db.get(ChatSession, session_id)


def list_sessions(db: Session, user_id: int) -> list[ChatSession]:
    query = select(ChatSession).where(ChatSession.user_id == user_id).order_by(ChatSession.id.desc())
    return list(db.scalars(query))


def save_exchange(db: Session, session_id: int, user_text: str, bot_text: str) -> tuple[Message, Message]:
    user_message = Message(session_id=session_id, sender="user", text=user_text)
    bot_message = Message(session_id=session_id, sender="bot", text=bot_text)
    db.add_all([user_message, bot_message])
    db.commit()
    db.refresh(user_message)
    db.refresh(bot_message)
    return user_message, bot_message