"""In-memory upload rate limiter: max 10 uploads/user/hour."""
from collections import defaultdict
from datetime import datetime, timedelta
from fastapi import HTTPException
from config import MAX_UPLOADS_PER_HOUR

# {user_id: [upload_timestamps]}
_log: dict[str, list[datetime]] = defaultdict(list)


def check_upload_rate_limit(user_id: str) -> None:
    """Raise HTTP 429 if the user has exceeded the upload rate limit."""
    now = datetime.utcnow()
    cutoff = now - timedelta(hours=1)

    # Prune old entries
    _log[user_id] = [t for t in _log[user_id] if t > cutoff]

    if len(_log[user_id]) >= MAX_UPLOADS_PER_HOUR:
        raise HTTPException(
            status_code=429,
            detail=f"Upload rate limit exceeded. Max {MAX_UPLOADS_PER_HOUR} uploads per hour.",
        )

    _log[user_id].append(now)
