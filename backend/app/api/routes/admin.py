from datetime import UTC, datetime
from pathlib import Path
from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_admin
from app.db.session import get_db
from app.models import Handbook, HandbookStatus, User
from app.schemas.handbook import HandbookCreate, HandbookOut, HandbookUpdate
from app.services.handbooks import handbook_to_out
from app.services.storage import storage

router = APIRouter(prefix="/admin", tags=["administration"])


@router.get("/handbooks", response_model=list[HandbookOut])
async def list_admin_handbooks(
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.scalars(select(Handbook).order_by(Handbook.created_at.desc()))
    return [await handbook_to_out(db, handbook) for handbook in result.all()]


@router.post("/handbooks", response_model=HandbookOut, status_code=201)
async def create_handbook(payload: HandbookCreate, admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    if await db.scalar(select(Handbook).where(Handbook.slug == payload.slug)):
        raise HTTPException(status_code=409, detail="Slug already exists")
    try:
        handbook = Handbook(
            **payload.model_dump(exclude={"status"}),
            status=HandbookStatus(payload.status),
            created_by_id=admin.id,
            published_at=datetime.now(UTC) if payload.status == "published" else None,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail="Invalid handbook status") from exc
    db.add(handbook)
    await db.commit()
    await db.refresh(handbook)
    return await handbook_to_out(db, handbook)


@router.patch("/handbooks/{handbook_id}", response_model=HandbookOut)
async def update_handbook(handbook_id: UUID, payload: HandbookUpdate, _: User = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    handbook = await db.get(Handbook, handbook_id)
    if not handbook:
        raise HTTPException(status_code=404, detail="Handbook not found")
    values = payload.model_dump(exclude_unset=True)
    if "status" in values:
        try:
            new_status = HandbookStatus(values.pop("status"))
        except ValueError as exc:
            raise HTTPException(status_code=422, detail="Invalid handbook status") from exc
        handbook.status = new_status
        if new_status == HandbookStatus.PUBLISHED and not handbook.published_at:
            handbook.published_at = datetime.now(UTC)
    for key, value in values.items():
        setattr(handbook, key, value)
    await db.commit()
    await db.refresh(handbook)
    return await handbook_to_out(db, handbook)


@router.post("/handbooks/{handbook_id}/upload", response_model=HandbookOut)
async def upload_pdf(
    handbook_id: UUID,
    file: UploadFile = File(...),
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    handbook = await db.get(Handbook, handbook_id)
    if not handbook:
        raise HTTPException(status_code=404, detail="Handbook not found")
    if file.content_type not in {"application/pdf", "application/octet-stream"} or not (file.filename or "").lower().endswith(".pdf"):
        raise HTTPException(status_code=415, detail="Only PDF uploads are accepted")
    try:
        stored_path, original_name = await storage.save_pdf(file)
    except ValueError as exc:
        raise HTTPException(status_code=413, detail=str(exc)) from exc
    if handbook.file_path:
        Path(handbook.file_path).unlink(missing_ok=True)
    handbook.file_path = stored_path
    handbook.file_name = original_name
    await db.commit()
    await db.refresh(handbook)
    return await handbook_to_out(db, handbook)
