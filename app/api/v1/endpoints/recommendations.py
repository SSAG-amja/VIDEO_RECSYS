from fastapi import APIRouter, HTTPException

from app.api.deps import AppSettings, DbSession, RedisClient
from app.schemas.responses import RecommendationMode, RecommendationResponse
from app.services.dynamic_retriever import UserNotFoundError
from app.services.recommendation import RecommendationOptions, get_recommendations
from app.utils.pagination import clamp_limit


router = APIRouter()


@router.get("/recommendations/{user_id}", response_model=RecommendationResponse)
def read_recommendations(
    user_id: int,
    db: DbSession,
    redis: RedisClient,
    settings: AppSettings,
    mode: RecommendationMode = RecommendationMode.ALL,
    limit: int = 10,
) -> RecommendationResponse:
    options = RecommendationOptions(
        user_id=user_id,
        mode=mode,
        limit=clamp_limit(limit, default=settings.recommendation_response_size),
    )
    try:
        return get_recommendations(db, redis, settings, options)
    except UserNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
