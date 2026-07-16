from datetime import UTC, datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models import Bookmark, Favorite, Handbook, HandbookStatus, Note, Rating, ReadingProgress, User
from app.schemas.library import (
    InteractionState,
    LibraryDashboard,
    LibraryItem,
    NoteUpdate,
    ProgressUpdate,
    RatingUpdate,
    ToggleUpdate,
)
from app.services.handbooks import handbook_to_out

router = APIRouter(prefix="/library", tags=["library"])


async def require_handbook(db: AsyncSession, handbook_id: UUID) -> Handbook:
    handbook = await db.get(Handbook, handbook_id)
    if not handbook:
        raise HTTPException(status_code=404, detail="Handbook not found")
    return handbook


async def get_state(db: AsyncSession, user_id: UUID, handbook_id: UUID) -> InteractionState:
    progress = await db.scalar(select(ReadingProgress).where(ReadingProgress.user_id == user_id, ReadingProgress.handbook_id == handbook_id))
    rating = await db.scalar(select(Rating).where(Rating.user_id == user_id, Rating.handbook_id == handbook_id))
    favorite = await db.scalar(select(Favorite).where(Favorite.user_id == user_id, Favorite.handbook_id == handbook_id))
    bookmark = await db.scalar(select(Bookmark).where(Bookmark.user_id == user_id, Bookmark.handbook_id == handbook_id))
    note = await db.scalar(select(Note).where(Note.user_id == user_id, Note.handbook_id == handbook_id))
    return InteractionState(
        handbook_id=handbook_id,
        current_page=progress.current_page if progress else 1,
        percent_complete=round(progress.percent_complete, 1) if progress else 0,
        rating=rating.score if rating else None,
        is_favorite=bool(favorite),
        is_bookmarked=bool(bookmark),
        note=note.content if note else "",
    )


@router.get("/me", response_model=LibraryDashboard)
async def my_library(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    handbooks = (
        await db.scalars(
            select(Handbook)
            .where(Handbook.status == HandbookStatus.PUBLISHED)
            .order_by(Handbook.created_at.desc())
        )
    ).all()
    items: list[LibraryItem] = []
    for handbook in handbooks:
        state = await get_state(db, user.id, handbook.id)
        if any([state.current_page > 1, state.rating, state.is_favorite, state.is_bookmarked, state.note]):
            items.append(
                LibraryItem(
                    handbook=await handbook_to_out(db, handbook),
                    current_page=state.current_page,
                    percent_complete=state.percent_complete,
                    rating=state.rating,
                    is_favorite=state.is_favorite,
                    is_bookmarked=state.is_bookmarked,
                    note=state.note,
                )
            )
    continue_reading = sorted([x for x in items if 0 < x.percent_complete < 100], key=lambda x: x.percent_complete, reverse=True)
    favorites = [x for x in items if x.is_favorite]
    rated = sorted([x for x in items if x.rating], key=lambda x: x.rating or 0, reverse=True)
    totals = {
        "books_in_library": len(items),
        "pages_read": sum(max(0, item.current_page - 1) for item in items),
        "favorites": len(favorites),
        "bookmarks": sum(1 for item in items if item.is_bookmarked),
        "average_rating_given": round(sum(item.rating or 0 for item in rated) / len(rated), 1) if rated else 0,
    }
    return LibraryDashboard(items=items, continue_reading=continue_reading, favorites=favorites, rated=rated, totals=totals)


@router.get("/{handbook_id}", response_model=InteractionState)
async def interaction_state(handbook_id: UUID, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    await require_handbook(db, handbook_id)
    return await get_state(db, user.id, handbook_id)


@router.put("/{handbook_id}/progress", response_model=InteractionState)
async def update_progress(handbook_id: UUID, payload: ProgressUpdate, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    handbook = await require_handbook(db, handbook_id)
    current_page = min(payload.current_page, max(handbook.page_count, 1))
    percent = round(min(100, (current_page / max(handbook.page_count, 1)) * 100), 2)
    record = await db.scalar(select(ReadingProgress).where(ReadingProgress.user_id == user.id, ReadingProgress.handbook_id == handbook_id))
    if record:
        record.current_page = current_page
        record.percent_complete = percent
        record.last_read_at = datetime.now(UTC)
    else:
        db.add(ReadingProgress(user_id=user.id, handbook_id=handbook_id, current_page=current_page, percent_complete=percent, last_read_at=datetime.now(UTC)))
    await db.commit()
    return await get_state(db, user.id, handbook_id)


@router.put("/{handbook_id}/rating", response_model=InteractionState)
async def update_rating(handbook_id: UUID, payload: RatingUpdate, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    await require_handbook(db, handbook_id)
    record = await db.scalar(select(Rating).where(Rating.user_id == user.id, Rating.handbook_id == handbook_id))
    if record:
        record.score = payload.score
    else:
        db.add(Rating(user_id=user.id, handbook_id=handbook_id, score=payload.score))
    await db.commit()
    return await get_state(db, user.id, handbook_id)


async def set_toggle(model, active: bool, user_id: UUID, handbook_id: UUID, db: AsyncSession):
    record = await db.scalar(select(model).where(model.user_id == user_id, model.handbook_id == handbook_id))
    if active and not record:
        db.add(model(user_id=user_id, handbook_id=handbook_id))
    elif not active and record:
        await db.execute(delete(model).where(model.id == record.id))
    await db.commit()


@router.put("/{handbook_id}/favorite", response_model=InteractionState)
async def update_favorite(handbook_id: UUID, payload: ToggleUpdate, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    await require_handbook(db, handbook_id)
    await set_toggle(Favorite, payload.active, user.id, handbook_id, db)
    return await get_state(db, user.id, handbook_id)


@router.put("/{handbook_id}/bookmark", response_model=InteractionState)
async def update_bookmark(handbook_id: UUID, payload: ToggleUpdate, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    await require_handbook(db, handbook_id)
    await set_toggle(Bookmark, payload.active, user.id, handbook_id, db)
    return await get_state(db, user.id, handbook_id)


@router.put("/{handbook_id}/note", response_model=InteractionState)
async def update_note(handbook_id: UUID, payload: NoteUpdate, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    await require_handbook(db, handbook_id)
    record = await db.scalar(select(Note).where(Note.user_id == user.id, Note.handbook_id == handbook_id))
    if record:
        record.content = payload.content
    else:
        db.add(Note(user_id=user.id, handbook_id=handbook_id, content=payload.content))
    await db.commit()
    return await get_state(db, user.id, handbook_id)
