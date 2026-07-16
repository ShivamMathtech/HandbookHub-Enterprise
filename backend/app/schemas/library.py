from uuid import UUID

from pydantic import BaseModel, Field

from app.schemas.handbook import HandbookOut


class ProgressUpdate(BaseModel):
    current_page: int = Field(ge=1)


class RatingUpdate(BaseModel):
    score: int = Field(ge=1, le=5)


class ToggleUpdate(BaseModel):
    active: bool


class NoteUpdate(BaseModel):
    content: str = Field(max_length=5000)


class LibraryItem(BaseModel):
    handbook: HandbookOut
    current_page: int
    percent_complete: float
    rating: int | None
    is_favorite: bool
    is_bookmarked: bool
    note: str


class LibraryDashboard(BaseModel):
    items: list[LibraryItem]
    continue_reading: list[LibraryItem]
    favorites: list[LibraryItem]
    rated: list[LibraryItem]
    totals: dict[str, int | float]


class InteractionState(BaseModel):
    handbook_id: UUID
    current_page: int = 1
    percent_complete: float = 0
    rating: int | None = None
    is_favorite: bool = False
    is_bookmarked: bool = False
    note: str = ""
