from fastapi import APIRouter, Depends, HTTPException, Path, status
from loguru import logger
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models import ChatSession, User
from app.repositories import chat as chat_repo
from app.schemas.chat import ChatReply, HistoryOut, MessageCreate, SessionOut
from app.services.bot import get_reply

router = APIRouter(prefix="/chat", tags=["chat"])


def load_session(db: Session, session_id: int, user: User) -> ChatSession:
    session = chat_repo.get_session(db, session_id)
    if session is None:
        logger.warning("Пользователь {} запросил несуществующую сессию {}", user.id, session_id)
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Сессия не найдена")
    if session.user_id != user.id:
        logger.warning("Пользователь {} пытался открыть чужую сессию {}", user.id, session_id)
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Эта сессия вам не принадлежит")
    return session


@router.post("/session", response_model=SessionOut, status_code=status.HTTP_201_CREATED)
async def create_session(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> ChatSession:
    session = chat_repo.create_session(db, user.id)
    logger.info("Создана сессия {} для пользователя {}", session.id, user.id)
    return session


@router.get("/sessions", response_model=list[SessionOut])
async def list_sessions(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[ChatSession]:
    return chat_repo.list_sessions(db, user.id)


@router.post("/message", response_model=ChatReply)
async def send_message(
    data: MessageCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> dict:
    session = load_session(db, data.session_id, user)
    user_message, bot_message = chat_repo.save_exchange(db, session.id, data.text, get_reply(data.text))
    logger.info("Сообщение в сессии {} от пользователя {}", session.id, user.id)
    return {"user_message": user_message, "bot_message": bot_message}


@router.get("/history/{session_id}", response_model=HistoryOut)
async def get_history(
    session_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> dict:
    session = load_session(db, session_id, user)
    return {"session_id": session.id, "messages": session.messages}