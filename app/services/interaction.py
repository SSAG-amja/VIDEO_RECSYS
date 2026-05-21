import logging

from redis import Redis
from redis.exceptions import RedisError

from app.core.config import Settings
from app.schemas.responses import InteractionAction, InteractionCreate


logger = logging.getLogger(__name__)


BLACKLIST_ACTIONS = {
    InteractionAction.PASSED,
    InteractionAction.WATCHED,
}


class InteractionCacheError(RuntimeError):
    pass


def _blacklist_key(user_id: int) -> str:
    return f"user:{user_id}:movie:blacklist"


def _recent_action_key(user_id: int) -> str:
    return f"user:{user_id}:recent_actions"


def record_interaction(redis: Redis, settings: Settings, payload: InteractionCreate) -> None:
    try:
        redis.lpush(_recent_action_key(payload.user_id), f"{payload.action.value}:{payload.movie_id}")
        redis.ltrim(_recent_action_key(payload.user_id), 0, settings.redis_recent_action_limit - 1)

        if payload.action in BLACKLIST_ACTIONS:
            key = _blacklist_key(payload.user_id)
            redis.sadd(key, payload.movie_id)
            redis.expire(key, settings.redis_blacklist_ttl_seconds)
    except RedisError as exc:
        raise InteractionCacheError("failed to record interaction cache") from exc


def get_blacklisted_movie_ids(redis: Redis, user_id: int) -> set[int]:
    try:
        values = redis.smembers(_blacklist_key(user_id))
        return {int(value) for value in values}
    except RedisError:
        logger.warning("redis blacklist unavailable user_id=%s", user_id, exc_info=True)
        return set()
