from pathlib import Path
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models import Handbook, HandbookStatus
from app.schemas.handbook import HandbookOut, PaginatedHandbooks
from app.services.handbooks import handbook_to_out

router = APIRouter(prefix="/handbooks", tags=["handbooks"])


@router.get("", response_model=PaginatedHandbooks)
async def list_handbooks(
    q: str | None = None,
    category: str | None = None,
    featured: bool | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(12, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    filters = [Handbook.status == HandbookStatus.PUBLISHED]
    if q:
        pattern = f"%{q.strip()}%"
        filters.append(or_(Handbook.title.ilike(pattern), Handbook.subtitle.ilike(pattern), Handbook.description.ilike(pattern)))
    if category:
        filters.append(Handbook.category == category)
    if featured is not None:
        filters.append(Handbook.is_featured == featured)

    total = await db.scalar(select(func.count(Handbook.id)).where(*filters)) or 0
    result = await db.scalars(
        select(Handbook)
        .where(*filters)
        .order_by(Handbook.is_featured.desc(), Handbook.published_at.desc(), Handbook.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    items = [await handbook_to_out(db, item) for item in result.all()]
    return PaginatedHandbooks(items=items, total=total, page=page, page_size=page_size)


@router.get("/{slug}", response_model=HandbookOut)
async def get_handbook(slug: str, db: AsyncSession = Depends(get_db)):
    handbook = await db.scalar(
        select(Handbook).where(Handbook.slug == slug, Handbook.status == HandbookStatus.PUBLISHED)
    )
    if not handbook:
        raise HTTPException(status_code=404, detail="Handbook not found")
    return await handbook_to_out(db, handbook)


@router.get("/{handbook_id}/file", name="handbook_file")
async def get_handbook_file(handbook_id: UUID, db: AsyncSession = Depends(get_db)):
    handbook = await db.get(Handbook, handbook_id)
    if not handbook or handbook.status != HandbookStatus.PUBLISHED:
        raise HTTPException(status_code=404, detail="Handbook not found")
    if not handbook.file_path or not Path(handbook.file_path).exists():
        raise HTTPException(status_code=404, detail="PDF file is not available")
    return FileResponse(
        handbook.file_path,
        media_type="application/pdf",
        filename=handbook.file_name or f"{handbook.slug}.pdf",
        content_disposition_type="inline",
    )
