from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, Text, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class MovieGenreMapping(Base):
    __tablename__ = "movie_genres"

    movie_id: Mapped[int] = mapped_column(ForeignKey("movies.id", ondelete="CASCADE"), primary_key=True)
    genre_id: Mapped[int] = mapped_column(ForeignKey("genres.id", ondelete="CASCADE"), primary_key=True)


class MovieOttMapping(Base):
    __tablename__ = "movie_otts"

    movie_id: Mapped[int] = mapped_column(ForeignKey("movies.id", ondelete="CASCADE"), primary_key=True)
    ott_id: Mapped[int] = mapped_column(ForeignKey("otts.id", ondelete="CASCADE"), primary_key=True)
    is_streaming: Mapped[bool] = mapped_column(Boolean, server_default=text("false"), nullable=False)
    is_rent: Mapped[bool] = mapped_column(Boolean, server_default=text("false"), nullable=False)
    is_buy: Mapped[bool] = mapped_column(Boolean, server_default=text("false"), nullable=False)


class MovieKeywordMapping(Base):
    __tablename__ = "movie_keywords"

    movie_id: Mapped[int] = mapped_column(ForeignKey("movies.id", ondelete="CASCADE"), primary_key=True)
    keyword_id: Mapped[int] = mapped_column(ForeignKey("keywords.id", ondelete="CASCADE"), primary_key=True)


class MovieActorMapping(Base):
    __tablename__ = "movie_actors"

    movie_id: Mapped[int] = mapped_column(ForeignKey("movies.id", ondelete="CASCADE"), primary_key=True)
    actor_id: Mapped[int] = mapped_column(ForeignKey("people.id", ondelete="CASCADE"), primary_key=True)
    cast_name: Mapped[str | None] = mapped_column(Text, nullable=True)


class MovieDirectorMapping(Base):
    __tablename__ = "movie_directors"

    movie_id: Mapped[int] = mapped_column(ForeignKey("movies.id", ondelete="CASCADE"), primary_key=True)
    director_id: Mapped[int] = mapped_column(ForeignKey("people.id", ondelete="CASCADE"), primary_key=True)


class UserInteraction(Base):
    __tablename__ = "user_interactions"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    movie_id: Mapped[int] = mapped_column(ForeignKey("movies.id", ondelete="CASCADE"), primary_key=True)
    is_pinned: Mapped[bool] = mapped_column(Boolean, server_default=text("false"), nullable=False)
    is_watched: Mapped[bool] = mapped_column(Boolean, server_default=text("false"), nullable=False)
    is_passed: Mapped[bool] = mapped_column(Boolean, server_default=text("false"), nullable=False)
    pinned_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    watched_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    passed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class UserGenre(Base):
    __tablename__ = "user_genres"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    genre_id: Mapped[int] = mapped_column(ForeignKey("genres.id", ondelete="CASCADE"), primary_key=True)


class UserOtt(Base):
    __tablename__ = "user_otts"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    ott_id: Mapped[int] = mapped_column(ForeignKey("otts.id", ondelete="CASCADE"), primary_key=True)


class UserFavoriteMovie(Base):
    __tablename__ = "user_favorite_movies"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    movie_id: Mapped[int] = mapped_column(ForeignKey("movies.id", ondelete="CASCADE"), primary_key=True)


class PlaylistMovie(Base):
    __tablename__ = "playlist_movies"

    playlist_id: Mapped[int] = mapped_column(ForeignKey("playlists.id", ondelete="CASCADE"), primary_key=True)
    movie_id: Mapped[int] = mapped_column(ForeignKey("movies.id", ondelete="CASCADE"), primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)


class PostHashtag(Base):
    __tablename__ = "post_hashtags"

    post_id: Mapped[int] = mapped_column(ForeignKey("posts.id", ondelete="CASCADE"), primary_key=True)
    hashtag_id: Mapped[int] = mapped_column(ForeignKey("hashtags.id", ondelete="CASCADE"), primary_key=True)


class Like(Base):
    __tablename__ = "likes"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    post_id: Mapped[int] = mapped_column(ForeignKey("posts.id", ondelete="CASCADE"), primary_key=True)


MovieOtt = MovieOttMapping
MovieActor = MovieActorMapping
