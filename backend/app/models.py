import uuid
from datetime import datetime
from enum import StrEnum

from sqlalchemy import Boolean, DateTime, Enum, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDMixin


class UserRole(StrEnum):
    READER = "reader"
    ADMIN = "admin"


class HandbookStatus(StrEnum):
    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"


class User(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(320), unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(120))
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, name="userrole", values_callable=lambda enum: [item.value for item in enum]),
        default=UserRole.READER,
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class Handbook(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "handbooks"

    slug: Mapped[str] = mapped_column(String(180), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(200))
    subtitle: Mapped[str] = mapped_column(String(300), default="")
    description: Mapped[str] = mapped_column(Text, default="")
    author: Mapped[str] = mapped_column(String(160), default="HandbookHub")
    category: Mapped[str] = mapped_column(String(80), default="General", index=True)
    tags: Mapped[list[str]] = mapped_column(JSONB, default=list)
    cover_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    file_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    file_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    page_count: Mapped[int] = mapped_column(Integer, default=1)
    status: Mapped[HandbookStatus] = mapped_column(
        Enum(
            HandbookStatus,
            name="handbookstatus",
            values_callable=lambda enum: [item.value for item in enum],
        ),
        default=HandbookStatus.DRAFT,
        index=True
    )
    is_featured: Mapped[bool] = mapped_column(Boolean, default=False)
    created_by_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    creator: Mapped[User | None] = relationship(lazy="joined")


class UserHandbookBase(UUIDMixin, TimestampMixin):
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    handbook_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("handbooks.id", ondelete="CASCADE"), index=True
    )

    @classmethod
    def unique_args(cls, name: str):
        return (UniqueConstraint("user_id", "handbook_id", name=name),)


class ReadingProgress(UserHandbookBase, Base):
    __tablename__ = "reading_progress"
    __table_args__ = UserHandbookBase.unique_args("uq_reading_progress_user_handbook")

    current_page: Mapped[int] = mapped_column(Integer, default=1)
    percent_complete: Mapped[float] = mapped_column(Float, default=0)
    last_read_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class Rating(UserHandbookBase, Base):
    __tablename__ = "ratings"
    __table_args__ = UserHandbookBase.unique_args("uq_ratings_user_handbook")

    score: Mapped[int] = mapped_column(Integer)


class Favorite(UserHandbookBase, Base):
    __tablename__ = "favorites"
    __table_args__ = UserHandbookBase.unique_args("uq_favorites_user_handbook")


class Bookmark(UserHandbookBase, Base):
    __tablename__ = "bookmarks"
    __table_args__ = UserHandbookBase.unique_args("uq_bookmarks_user_handbook")


class Note(UserHandbookBase, Base):
    __tablename__ = "notes"
    __table_args__ = UserHandbookBase.unique_args("uq_notes_user_handbook")

    content: Mapped[str] = mapped_column(Text, default="")
