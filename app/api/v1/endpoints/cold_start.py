from datetime import datetime

from fastapi import APIRouter, HTTPException

from app.api.deps import AppSettings, DbSession
from app.schemas.responses import ColdStartRequest, ColdStartResponse
from app.services.dynamic_retriever import UserNotFoundError, build_cold_start_pool


router = APIRouter()


@router.post("/cold-start", response_model=ColdStartResponse)
def create_cold_start_pool(
    payload: ColdStartRequest,
    db: DbSession,
    settings: AppSettings,
) -> ColdStartResponse:
    try:
        inserted_count = build_cold_start_pool(db, payload, settings.recommendation_pool_size)
    except UserNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return ColdStartResponse(
        status="ok",
        user_id=payload.user_id,
        inserted_count=inserted_count,
        created_at=datetime.utcnow(),
    )
