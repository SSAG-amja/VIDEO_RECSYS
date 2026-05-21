from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.mapping import Like, PlaylistMovie, UserInteraction
from app.models.playlist import Playlist
from app.models.post import Post
from app.models.reply import Reply
from app.models.user import User


def user_exists(db: Session, user_id: int) -> bool:
    return db.scalar(select(User.id).where(User.id == user_id)) is not None


def load_worker_user_ids(db: Session) -> list[int]:
    user_ids = set(db.scalars(select(UserInteraction.user_id).distinct()).all())
    user_ids.update(
        db.scalars(
            select(Playlist.user_id)
            .join(PlaylistMovie, PlaylistMovie.playlist_id == Playlist.id)
            .distinct()
        ).all()
    )
    user_ids.update(
        db.scalars(
            select(Post.user_id)
            .where(post_has_recommendable_target())
            .distinct()
        ).all()
    )
    user_ids.update(
        db.scalars(
            select(Like.user_id)
            .join(Post, Post.id == Like.post_id)
            .where(post_has_recommendable_target())
            .distinct()
        ).all()
    )
    user_ids.update(
        db.scalars(
            select(Reply.user_id)
            .join(Post, Post.id == Reply.post_id)
            .where(post_has_recommendable_target())
            .distinct()
        ).all()
    )
    return sorted(user_ids)


def post_has_recommendable_target():
    return (
        ((Post.is_playlist.is_(False)) & (Post.movie_id.is_not(None)))
        | ((Post.is_playlist.is_(True)) & (Post.playlist_id.is_not(None)))
    )
