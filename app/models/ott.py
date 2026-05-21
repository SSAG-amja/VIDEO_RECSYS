from sqlalchemy import Identity, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Ott(Base):
    __tablename__ = "otts"

    id: Mapped[int] = mapped_column(Integer, Identity(always=True), primary_key=True, index=True)
    tmdb_id: Mapped[int | None] = mapped_column(Integer, unique=True, index=True, nullable=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    name_ko: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
