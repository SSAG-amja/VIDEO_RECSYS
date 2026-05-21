from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.movie import Movie
from app.models.recommendations import Recommendation


def load_precomputed_candidates(db: Session, user_id: int, limit: int) -> list[tuple[Recommendation, Movie]]:
    stmt = (
        select(Recommendation, Movie)
        .join(Movie, Movie.id == Recommendation.movie_id)
        .where(Recommendation.user_id == user_id)
        .order_by(Recommendation.rank)
        .limit(limit)
    )
    return list(db.execute(stmt).all())


def replace_user_recommendation_rows(
    db: Session,
    user_id: int,
    recommendation_rows: list[Recommendation],
) -> None:
    db.query(Recommendation).filter(Recommendation.user_id == user_id).delete()
    db.add_all(recommendation_rows)
