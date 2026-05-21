from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.mapping import (
    MovieActorMapping,
    MovieDirectorMapping,
    MovieGenreMapping,
    MovieKeywordMapping,
    UserFavoriteMovie,
    UserGenre,
    UserOtt,
)


def load_user_favorite_movie_ids(db: Session, user_id: int) -> list[int]:
    return list(db.scalars(select(UserFavoriteMovie.movie_id).where(UserFavoriteMovie.user_id == user_id)))


def load_user_genre_ids(db: Session, user_id: int) -> list[int]:
    return list(db.scalars(select(UserGenre.genre_id).where(UserGenre.user_id == user_id)))


def load_user_ott_ids(db: Session, user_id: int) -> list[int]:
    return list(db.scalars(select(UserOtt.ott_id).where(UserOtt.user_id == user_id)))


def load_movie_genre_ids(db: Session, movie_ids: list[int]) -> list[int]:
    return _mapping_values(db, MovieGenreMapping.genre_id, MovieGenreMapping.movie_id, movie_ids)


def load_movie_keyword_ids(db: Session, movie_ids: list[int]) -> list[int]:
    return _mapping_values(db, MovieKeywordMapping.keyword_id, MovieKeywordMapping.movie_id, movie_ids)


def load_movie_actor_ids(db: Session, movie_ids: list[int]) -> list[int]:
    return _mapping_values(db, MovieActorMapping.actor_id, MovieActorMapping.movie_id, movie_ids)


def load_movie_director_ids(db: Session, movie_ids: list[int]) -> list[int]:
    return _mapping_values(db, MovieDirectorMapping.director_id, MovieDirectorMapping.movie_id, movie_ids)


def _mapping_values(db: Session, value_column, movie_column, movie_ids: list[int]) -> list[int]:
    if not movie_ids:
        return []
    return list(db.scalars(select(value_column).where(movie_column.in_(movie_ids)).distinct()))
