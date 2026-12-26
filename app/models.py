
import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    Float
)

from sqlalchemy.dialects.postgresql import UUID

from app.database import Base


def utc_now():
    return datetime.now(timezone.utc)


# --------------------------------
# 1. Chat Sessions
# --------------------------------

class ChatSession(Base):
    __tablename__ = "sessions"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    created_at = Column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False
    )


# --------------------------------
# 2. Chat Messages
# --------------------------------

class Message(Base):
    __tablename__ = "messages"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    session_id = Column(
        UUID(as_uuid=True),
        ForeignKey("sessions.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    role = Column(
        String(20),
        nullable=False
    )

    content = Column(
        Text,
        nullable=False
    )

    tokens = Column(
        Integer,
        default=0
    )

    created_at = Column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False
    )


# --------------------------------
# 3. API Request Logs
# --------------------------------

class APIRequestLog(Base):
    __tablename__ = "api_request_logs"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    key_hash = Column(
        String(64),
        nullable=False,
        index=True
    )

    created_at = Column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
        index=True
    )


# --------------------------------
# 4. Session Usage
# --------------------------------

class SessionUsage(Base):
    __tablename__ = "session_usage"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    session_id = Column(
        UUID(as_uuid=True),
        ForeignKey("sessions.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    prompt_tokens = Column(
        Integer,
        default=0
    )

    completion_tokens = Column(
        Integer,
        default=0
    )

    total_tokens = Column(
        Integer,
        default=0
    )

    cost_usd = Column(
        Float,
        default=0.0
    )

    created_at = Column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False
    )
