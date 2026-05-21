from app.models.genre import Genre
from app.models.hashtag import Hashtag
from app.models.keyword import Keyword
from app.models.mapping import (
    Like,
    MovieActor,
    MovieActorMapping,
    MovieDirectorMapping,
    MovieGenreMapping,
    MovieKeywordMapping,
    MovieOtt,
    MovieOttMapping,
    PlaylistMovie,
    PostHashtag,
    UserFavoriteMovie,
    UserGenre,
    UserInteraction,
    UserOtt,
)
from app.models.movie import Movie
from app.models.ott import Ott
from app.models.people import People
from app.models.playlist import Playlist
from app.models.post import Post
from app.models.recommendations import Recommendation
from app.models.reply import Reply
from app.models.user import User

__all__ = [
    "Genre",
    "Hashtag",
    "Keyword",
    "Movie",
    "MovieActor",
    "MovieActorMapping",
    "MovieDirectorMapping",
    "MovieGenreMapping",
    "MovieKeywordMapping",
    "MovieOtt",
    "MovieOttMapping",
    "Ott",
    "People",
    "Like",
    "Playlist",
    "PlaylistMovie",
    "Post",
    "PostHashtag",
    "Recommendation",
    "Reply",
    "User",
    "UserFavoriteMovie",
    "UserGenre",
    "UserInteraction",
    "UserOtt",
]
