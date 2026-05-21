from dataclasses import dataclass
from datetime import date

from redis import Redis
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.crud.movies import load_movie_ott_map
from app.crud.onboarding import load_user_ott_ids
from app.crud.recommendations import load_precomputed_candidates
from app.models.movie import Movie
from app.models.recommendations import Recommendation
from app.schemas.responses import RecommendationMode, RecommendationResponse
from app.services.dynamic_retriever import ensure_user_exists, find_contextual_candidates
from app.services.interaction import get_blacklisted_movie_ids


@dataclass(frozen=True)
class RecommendationOptions:
    user_id: int
    mode: RecommendationMode
    limit: int


def get_recommendations(
    db: Session,
    redis: Redis,
    settings: Settings,
    options: RecommendationOptions,
) -> RecommendationResponse:
    ensure_user_exists(db, options.user_id)
    blacklisted_ids = get_blacklisted_movie_ids(redis, options.user_id)
    subscribed_ott_ids = set(load_user_ott_ids(db, options.user_id))
    rows = load_precomputed_candidates(db, options.user_id, settings.recommendation_pool_size)

    if len(rows) < options.limit:
        rows.extend(
            _as_dynamic_rows(
                find_contextual_candidates(
                    db,
                    ott_ids=subscribed_ott_ids if options.mode == RecommendationMode.SUBSCRIBED_ONLY else None,
                    limit=settings.recommendation_pool_size,
                )
            )
        )

    ranked = _rank_rows(
        db,
        rows,
        blacklisted_ids=blacklisted_ids,
        subscribed_ott_ids=subscribed_ott_ids,
        settings=settings,
        options=options,
    )

    if options.mode == RecommendationMode.SUBSCRIBED_ONLY and len(ranked) < options.limit:
        dynamic_rows = _as_dynamic_rows(
            find_contextual_candidates(
                db,
                ott_ids=subscribed_ott_ids,
                limit=settings.recommendation_pool_size,
            )
        )
        ranked = _rank_rows(
            db,
            [*rows, *dynamic_rows],
            blacklisted_ids=blacklisted_ids,
            subscribed_ott_ids=subscribed_ott_ids,
            settings=settings,
            options=options,
        )

    movie_ids = [movie.id for _score, _recommendation, movie in ranked[: options.limit]]
    return RecommendationResponse(user_id=options.user_id, mode=options.mode, movie_ids=movie_ids)


def _rank_rows(
    db: Session,
    rows: list[tuple[Recommendation, Movie]],
    *,
    blacklisted_ids: set[int],
    subscribed_ott_ids: set[int],
    settings: Settings,
    options: RecommendationOptions,
) -> list[tuple[float, Recommendation, Movie]]:
    ranked: list[tuple[float, Recommendation, Movie]] = []
    seen_movie_ids: set[int] = set()
    movie_ids = [movie.id for _recommendation, movie in rows]
    movie_ott_map = load_movie_ott_map(db, movie_ids)
    for recommendation, movie in rows:
        if movie.id in blacklisted_ids or movie.id in seen_movie_ids:
            continue
        seen_movie_ids.add(movie.id)

        movie_ott_ids = movie_ott_map.get(movie.id, set())
        is_subscribed = bool(subscribed_ott_ids and movie_ott_ids.intersection(subscribed_ott_ids))
        if options.mode == RecommendationMode.SUBSCRIBED_ONLY and not is_subscribed:
            continue
        if options.mode == RecommendationMode.SUBSCRIBED_ONLY and _is_unreleased(movie):
            continue

        score = recommendation.score
        if is_subscribed:
            score *= settings.subscribed_ott_bonus

        ranked.append((score, recommendation, movie))

    ranked.sort(key=lambda item: item[0], reverse=True)
    return ranked


def _as_dynamic_rows(movies: list[Movie]) -> list[tuple[Recommendation, Movie]]:
    return [
        (
            Recommendation(
                user_id=0,
                movie_id=movie.id,
                score=movie.popularity or 0.0,
                rank=index,
                source="dynamic",
                source_scores={"dynamic": movie.popularity or 0.0},
            ),
            movie,
        )
        for index, movie in enumerate(movies, start=1)
    ]

def _is_unreleased(movie: Movie) -> bool:
    return movie.release_date is not None and movie.release_date > date.today()
