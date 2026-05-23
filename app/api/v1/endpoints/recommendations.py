from fastapi import APIRouter, HTTPException

from app.api.deps import AppSettings, DbSession, RedisClient
from app.schemas.responses import RecommendationMode, RecommendationResponse
from app.services.dynamic_retriever import UserNotFoundError
from app.services.recommendation import RecommendationOptions, get_recommendations
from app.utils.pagination import clamp_limit


router = APIRouter()


# 2026.05.23 김호영
# 추천 조회에 offset pagination과 최대 200개 limit 제한을 적용한다.
@router.get("/recommendations/{user_id}", response_model=RecommendationResponse)
def read_recommendations(
    user_id: int,
    db: DbSession,
    redis: RedisClient,
    settings: AppSettings,
    mode: RecommendationMode = RecommendationMode.ALL,
    limit: int = 10,
    offset: int = 0,
) -> RecommendationResponse:
    options = RecommendationOptions(
        user_id=user_id,
        mode=mode,
        limit=clamp_limit(limit, default=settings.recommendation_response_size, maximum=200),
        offset=max(0, offset),
    )
    try:
        return get_recommendations(db, redis, settings, options)
    except UserNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
