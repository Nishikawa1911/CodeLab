"""
Пайдаланушының сұраныс лимитін бақылау (rate limiting).

Қарапайым бірақ сенімді тәсіл қолданылады: Redis немесе сыртқы кэш керек
етілмейді — соңғы 1 сағат ішінде осы пайдаланушы жасаған AIInteraction
жазбаларының санын тікелей PostgreSQL-ден санаймыз. Жобаның ауқымы үшін
(бір уақытта көп емес студент) бұл жеткілікті әрі қосымша инфрақұрылымсыз
жұмыс істейді.
"""
import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.ai_assistant.models import AIInteraction
from app.core.config import settings
from app.core.exceptions import AppException
from fastapi import status


class RateLimitExceededError(AppException):
    status_code = status.HTTP_429_TOO_MANY_REQUESTS
    error_code = "AI_RATE_LIMIT_EXCEEDED"


def count_recent_requests(db: Session, user_id: uuid.UUID) -> int:
    since = datetime.now(timezone.utc) - timedelta(hours=1)
    count = db.scalar(
        select(func.count())
        .select_from(AIInteraction)
        .where(AIInteraction.user_id == user_id, AIInteraction.created_at >= since)
    )
    return count or 0


def ensure_within_limit(db: Session, user_id: uuid.UUID) -> int:
    """
    Лимитке жетпегенін тексереді және осы сұраныстан КЕЙІН қалатын санды қайтарады.
    Лимит толық болса, RateLimitExceededError (HTTP 429) көтереді.
    """
    used = count_recent_requests(db, user_id)
    limit = settings.AI_RATE_LIMIT_PER_HOUR
    if used >= limit:
        raise RateLimitExceededError(
            f"AI көмекшісіне сағаттық лимит ({limit} сұраныс) толды. "
            "Бір сағаттан кейін қайта көріңіз."
        )
    return max(limit - used - 1, 0)
