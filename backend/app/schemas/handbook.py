from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class HandbookCreate(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    slug: str = Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    subtitle: str = Field(default="", max_length=300)
    description: str = ""
    author: str = Field(default="HandbookHub", max_length=160)
    category: str = Field(default="General", max_length=80)
    tags: list[str] = Field(default_factory=list)
    cover_url: str | None = None
    page_count: int = Field(default=1, ge=1)
    status: str = "draft"
    is_featured: bool = False


class HandbookUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=200)
    subtitle: str | None = Field(default=None, max_length=300)
    description: str | None = None
    author: str | None = Field(default=None, max_length=160)
    category: str | None = Field(default=None, max_length=80)
    tags: list[str] | None = None
    cover_url: str | None = None
    page_count: int | None = Field(default=None, ge=1)
    status: str | None = None
    is_featured: bool | None = None


class HandbookOut(BaseModel):
    id: UUID
    slug: str
    title: str
    subtitle: str
    description: str
    author: str
    category: str
    tags: list[str]
    cover_url: str | None
    page_count: int
    status: str
    is_featured: bool
    has_file: bool
    average_rating: float
    ratings_count: int
    created_at: datetime


class PaginatedHandbooks(BaseModel):
    items: list[HandbookOut]
    total: int
    page: int
    page_size: int
