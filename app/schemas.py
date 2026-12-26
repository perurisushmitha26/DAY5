from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1)


class SessionResponse(BaseModel):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True


class MessageResponse(BaseModel):
    id: int
    session_id: UUID
    role: str
    content: str
    tokens: int
    created_at: datetime

    class Config:
        from_attributes = True


class SessionUsageResponse(BaseModel):
    session_id: UUID
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    cost_usd: float
