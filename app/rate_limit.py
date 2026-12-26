
import hashlib
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models import APIRequestLog


def check_rate_limit(db: Session, api_key: str):
    key_hash = hashlib.sha256(
        api_key.encode("utf-8")
    ).hexdigest()

    one_hour_ago = (
        datetime.now(timezone.utc) - timedelta(hours=1)
    )

    count = (
        db.query(APIRequestLog)
        .filter(
            APIRequestLog.key_hash == key_hash,
            APIRequestLog.created_at >= one_hour_ago
        )
        .count()
    )

    if count >= 20:
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded"
        )

    db.add(APIRequestLog(key_hash=key_hash))
    db.commit()
