import asyncio
from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy import select

from app.core.config import settings
from app.core.security import hash_password
from app.db.session import AsyncSessionLocal
from app.models import Handbook, HandbookStatus, User, UserRole
from app.sample_pdf import create_sample_pdf

SAMPLE_BOOKS = [
    {
        "slug": "python-handbook",
        "title": "Python Handbook",
        "subtitle": "A practical path from fundamentals to production Python",
        "description": "Learn syntax, functions, OOP, testing, APIs, packaging, and clean architecture.",
        "author": "Shivam Singh",
        "category": "Programming",
        "tags": ["Python", "Programming"],
        "cover_url": "https://images.unsplash.com/photo-1526379095098-d400fd0bf935?auto=format&fit=crop&w=800&q=80",
        "page_count": 14,
        "is_featured": False,
    },
    {
        "slug": "system-design-handbook",
        "title": "System Design Handbook",
        "subtitle": "Design scalable, reliable, and maintainable systems",
        "description": "Architecture patterns, distributed systems, caching, queues, databases, and estimation.",
        "author": "Shivam Singh",
        "category": "System Design",
        "tags": ["Architecture", "Scalability"],
        "cover_url": "https://images.unsplash.com/photo-1558494949-ef010cbdcc31?auto=format&fit=crop&w=800&q=80",
        "page_count": 14,
        "is_featured": True,
    },
    {
        "slug": "fastapi-guide",
        "title": "FastAPI Enterprise Guide",
        "subtitle": "Build secure and scalable Python APIs",
        "description": "Authentication, PostgreSQL, testing, deployment, background jobs, and observability.",
        "author": "Shivam Singh",
        "category": "Backend",
        "tags": ["FastAPI", "API", "Python"],
        "cover_url": "https://images.unsplash.com/photo-1555949963-ff9fe0c870eb?auto=format&fit=crop&w=800&q=80",
        "page_count": 14,
        "is_featured": False,
    },
    {
        "slug": "docker-handbook",
        "title": "Docker Handbook",
        "subtitle": "Build, ship, and operate containers confidently",
        "description": "Images, containers, networking, Compose, security, and production deployment.",
        "author": "Shivam Singh",
        "category": "DevOps",
        "tags": ["Docker", "DevOps"],
        "cover_url": "https://images.unsplash.com/photo-1605745341112-85968b19335b?auto=format&fit=crop&w=800&q=80",
        "page_count": 14,
        "is_featured": False,
    },
    {
        "slug": "sql-interview-handbook",
        "title": "SQL Interview Handbook",
        "subtitle": "Practice SQL from beginner to MNC interview level",
        "description": "Queries, joins, windows, optimization, schema design, and realistic interview exercises.",
        "author": "Shivam Singh",
        "category": "Databases",
        "tags": ["SQL", "Interview"],
        "cover_url": "https://images.unsplash.com/photo-1544383835-bda2bc66a55d?auto=format&fit=crop&w=800&q=80",
        "page_count": 14,
        "is_featured": False,
    },
]


async def seed() -> None:
    async with AsyncSessionLocal() as db:
        admin = await db.scalar(select(User).where(User.email == "admin@handbookhub.local"))
        if not admin:
            admin = User(
                email="admin@handbookhub.local",
                full_name="HandbookHub Admin",
                password_hash=hash_password("Admin@12345"),
                role=UserRole.ADMIN,
            )
            db.add(admin)
        reader = await db.scalar(select(User).where(User.email == "reader@handbookhub.local"))
        if not reader:
            db.add(
                User(
                    email="reader@handbookhub.local",
                    full_name="Demo Reader",
                    password_hash=hash_password("Reader@12345"),
                    role=UserRole.READER,
                )
            )
        await db.flush()
        for data in SAMPLE_BOOKS:
            pdf_path = Path(settings.storage_root) / "uploads" / f"seed-{data['slug']}.pdf"
            page_count = create_sample_pdf(
                pdf_path, data["title"], data["subtitle"], data["author"]
            ) if not pdf_path.exists() else data["page_count"]
            existing = await db.scalar(select(Handbook).where(Handbook.slug == data["slug"]))
            if not existing:
                db.add(
                    Handbook(
                        **{**data, "page_count": page_count},
                        file_path=str(pdf_path),
                        file_name=f"{data['slug']}.pdf",
                        status=HandbookStatus.PUBLISHED,
                        created_by_id=admin.id,
                        published_at=datetime.now(UTC),
                    )
                )
            elif not existing.file_path:
                existing.file_path = str(pdf_path)
                existing.file_name = f"{data['slug']}.pdf"
                existing.page_count = page_count
        await db.commit()


if __name__ == "__main__":
    asyncio.run(seed())
