from fastapi import APIRouter, HTTPException

from app.api.deps import AppSettings, RedisClient
from app.schemas.responses import InteractionCreate, InteractionResponse
from app.services.interaction import InteractionCacheError, record_interaction


router = APIRouter()


@router.post("/interactions", response_model=InteractionResponse)
def create_interaction(
    payload: InteractionCreate,
    redis: RedisClient,
    settings: AppSettings,
) -> InteractionResponse:
    try:
        record_interaction(redis, settings, payload)
    except InteractionCacheError as exc:
        raise HTTPException(status_code=503, detail="interaction cache unavailable") from exc
    return InteractionResponse(
        status="ok",
        user_id=payload.user_id,
        movie_id=payload.movie_id,
        action=payload.action,
    )
