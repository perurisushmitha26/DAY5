from uuid import UUID
from sqlalchemy.orm import Session

from app.models import Message


def get_chat_history(
    db: Session,
    session_id: UUID,
    window_size: int = 20
):
    # Load full history from PostgreSQL
    messages = db.query(Message).filter(
        Message.session_id == session_id
    ).order_by(Message.created_at.asc()).all()

    # Apply sliding window
    recent_messages = messages[-window_size:]

    return [
        {
            "role": message.role,
            "content": message.content
        }
        for message in recent_messages
    ]