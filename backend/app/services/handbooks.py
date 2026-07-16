from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Handbook, Rating
from app.schemas.handbook import HandbookOut


async def handbook_to_out(db: AsyncSession, handbook: Handbook) -> HandbookOut:
    rating_row = await db.execute(
        select(func.coalesce(func.avg(Rating.score), 0), func.count(Rating.id)).where(
            Rating.handbook_id == handbook.id
        )
    )
    average, count = rating_row.one()
    return HandbookOut(
        id=handbook.id,
        slug=handbook.slug,
        title=handbook.title,
        subtitle=handbook.subtitle,
        description=handbook.description,
        author=handbook.author,
        category=handbook.category,
        tags=handbook.tags or [],
        cover_url=handbook.cover_url,
        page_count=handbook.page_count,
        status=handbook.status.value,
        is_featured=handbook.is_featured,
        has_file=bool(handbook.file_path),
        average_rating=round(float(average or 0), 1),
        ratings_count=int(count or 0),
        created_at=handbook.created_at,
    )
