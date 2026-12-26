import os
import logging
import time
from uuid import UUID

from fastapi import (
    APIRouter, Depends, HTTPException, status
)
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
from google import genai

from app.database import get_db
from app.models import (
    ChatSession, Message, SessionUsage
)
from app.schemas import (
    ChatRequest, SessionResponse,
    MessageResponse, SessionUsageResponse
)
from app.auth import require_api_key
from app.rate_limit import check_rate_limit

from tenacity import (
    Retrying, stop_after_attempt,
    wait_exponential, retry_if_exception_type
)

router = APIRouter()
logger = logging.getLogger(__name__)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)

if not GEMINI_API_KEY:
    raise RuntimeError("GEMINI_API_KEY is missing in .env")

client = genai.Client(api_key=GEMINI_API_KEY)


# TASK 1: CREATE SESSION
@router.post(
    "/sessions",
    response_model=SessionResponse,
    status_code=status.HTTP_201_CREATED
)
def create_session(
    db: Session = Depends(get_db),
    api_key: str = Depends(require_api_key)
):
    new_session = ChatSession()

    db.add(new_session)
    db.commit()
    db.refresh(new_session)

    return new_session


# TASK 1: GET SESSION MESSAGES
@router.get(
    "/sessions/{id}/messages",
    response_model=list[MessageResponse]
)
def get_messages(
    id: UUID,
    db: Session = Depends(get_db),
    api_key: str = Depends(require_api_key)
):
    chat_session = (
        db.query(ChatSession)
        .filter(ChatSession.id == id)
        .first()
    )

    if not chat_session:
        raise HTTPException(
            status_code=404,
            detail="Session not found"
        )

    return (
        db.query(Message)
        .filter(Message.session_id == id)
        .order_by(Message.created_at.asc())
        .all()
    )


# TASK 1: DELETE SESSION
@router.delete("/sessions/{id}")
def delete_session(
    id: UUID,
    db: Session = Depends(get_db),
    api_key: str = Depends(require_api_key)
):
    chat_session = (
        db.query(ChatSession)
        .filter(ChatSession.id == id)
        .first()
    )

    if not chat_session:
        raise HTTPException(
            status_code=404,
            detail="Session not found"
        )

    db.delete(chat_session)
    db.commit()

    return {
        "message": "Session deleted successfully",
        "session_id": str(id)
    }


# TASK 2: GEMINI STREAM WITH RETRIES
def get_gemini_stream(contents):
    retryer = Retrying(
        stop=stop_after_attempt(3),
        wait=wait_exponential(
            multiplier=1,
            min=2,
            max=8
        ),
        retry=retry_if_exception_type(Exception),
        reraise=True
    )

    return retryer(
        lambda: list(
            client.models.generate_content_stream(
                model=GEMINI_MODEL,
                contents=contents
            )
        )
    )


# TASK 2: STREAMING CHAT
@router.post("/sessions/{id}/chat")
def chat(
    id: UUID,
    request: ChatRequest,
    db: Session = Depends(get_db),
    api_key: str = Depends(require_api_key)
):
    chat_session = (
        db.query(ChatSession)
        .filter(ChatSession.id == id)
        .first()
    )

    if not chat_session:
        raise HTTPException(
            status_code=404,
            detail="Session not found"
        )

    check_rate_limit(db, api_key)

    uuser_message = Message(
    session_id=id,
    role="user",
    content=request.message,
    tokens=0
)

    db.add(user_message)
    db.commit()
    db.refresh(user_message)


    history_limit = int(
        os.getenv("HISTORY_WINDOW_MESSAGES", "20")
    )

    history = (
        db.query(Message)
        .filter(Message.session_id == id)
        .order_by(Message.created_at.desc())
        .limit(history_limit)
        .all()
    )

    history.reverse()

    contents = []

    for msg in history:
        contents.append({
            "role": (
                "model" if msg.role == "assistant"
                else "user"
            ),
            "parts": [{"text": msg.content}]
        })

    try:
        chunks = get_gemini_stream(contents)

    except Exception:
        logger.exception("Gemini API failed")

        raise HTTPException(
            status_code=503,
            detail=(
                "AI service is temporarily unavailable. "
                "Please try again later."
            )
        )

    def generate():
        answer_parts = []
        prompt_tokens = 0
        completion_tokens = 0

        try:
            for chunk in chunks:
                text = chunk.text or ""

                if text:
                    answer_parts.append(text)
                    yield text

                usage = getattr(
                    chunk, "usage_metadata", None
                )

                if usage:
                    prompt_tokens = (
                        getattr(
                            usage,
                            "prompt_token_count",
                            0
                        ) or prompt_tokens
                    )

                    completion_tokens = (
                        getattr(
                            usage,
                            "candidates_token_count",
                            0
                        ) or completion_tokens
                    )

            answer = "".join(answer_parts)
            total_tokens = (
                prompt_tokens + completion_tokens
            )

            input_rate = float(
                os.getenv(
                    "GEMINI_INPUT_COST_PER_MILLION", "0"
                )
            )

            output_rate = float(
                os.getenv(
                    "GEMINI_OUTPUT_COST_PER_MILLION", "0"
                )
            )

            cost = (
                prompt_tokens * input_rate
                + completion_tokens * output_rate
            ) / 1_000_000

            assistant_message = Message(
                session_id=id,
                role="assistant",
                content=answer,
                tokens=completion_tokens
            )

            db.add(assistant_message)

            usage_record = SessionUsage(
                session_id=id,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                total_tokens=total_tokens,
                cost_usd=cost
            )

            db.add(usage_record)
            db.commit()

        except Exception:
            db.rollback()
            logger.exception("Streaming or database error")
            yield (
                "\n[AI response could not be completed. "
                "Please try again.]"
            )

    return StreamingResponse(
        generate(),
        media_type="text/plain"
    )


# TASK 2: GET SESSION TOKEN AND COST USAGE
@router.get(
    "/sessions/{id}/usage",
    response_model=SessionUsageResponse
)
def get_session_usage(
    id: UUID,
    db: Session = Depends(get_db),
    api_key: str = Depends(require_api_key)
):
    chat_session = (
        db.query(ChatSession)
        .filter(ChatSession.id == id)
        .first()
    )

    if not chat_session:
        raise HTTPException(
            status_code=404,
            detail="Session not found"
        )

    totals = db.query(
        func.coalesce(
            func.sum(SessionUsage.prompt_tokens), 0
        ),
        func.coalesce(
            func.sum(SessionUsage.completion_tokens), 0
        ),
        func.coalesce(
            func.sum(SessionUsage.total_tokens), 0
        ),
        func.coalesce(
            func.sum(SessionUsage.cost_usd), 0.0
        )
    ).filter(
        SessionUsage.session_id == id
    ).first()

    return {
        "session_id": id,
        "prompt_tokens": int(totals[0]),
        "completion_tokens": int(totals[1]),
        "total_tokens": int(totals[2]),
        "cost_usd": float(totals[3])
    }
