"""initial schema

Revision ID: 0001_initial
Revises:
Create Date: 2026-07-16
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    user_role = postgresql.ENUM("reader", "admin", name="userrole", create_type=False)
    handbook_status = postgresql.ENUM("draft", "published", "archived", name="handbookstatus", create_type=False)
    user_role.create(op.get_bind(), checkfirst=True)
    handbook_status.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("email", sa.String(320), nullable=False),
        sa.Column("full_name", sa.String(120), nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("role", user_role, nullable=False, server_default="reader"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    op.create_table(
        "handbooks",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("slug", sa.String(180), nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("subtitle", sa.String(300), nullable=False, server_default=""),
        sa.Column("description", sa.Text(), nullable=False, server_default=""),
        sa.Column("author", sa.String(160), nullable=False, server_default="HandbookHub"),
        sa.Column("category", sa.String(80), nullable=False, server_default="General"),
        sa.Column("tags", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default="[]"),
        sa.Column("cover_url", sa.String(500), nullable=True),
        sa.Column("file_path", sa.String(500), nullable=True),
        sa.Column("file_name", sa.String(255), nullable=True),
        sa.Column("page_count", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("status", handbook_status, nullable=False, server_default="draft"),
        sa.Column("is_featured", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_by_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_handbooks_slug", "handbooks", ["slug"], unique=True)
    op.create_index("ix_handbooks_status", "handbooks", ["status"])
    op.create_index("ix_handbooks_category", "handbooks", ["category"])

    for table_name, extra_columns in [
        ("reading_progress", [
            sa.Column("current_page", sa.Integer(), nullable=False, server_default="1"),
            sa.Column("percent_complete", sa.Float(), nullable=False, server_default="0"),
            sa.Column("last_read_at", sa.DateTime(timezone=True), nullable=False),
        ]),
        ("ratings", [
            sa.Column("score", sa.Integer(), nullable=False),
        ]),
        ("favorites", []),
        ("bookmarks", []),
        ("notes", [
            sa.Column("content", sa.Text(), nullable=False, server_default=""),
        ]),
    ]:
        op.create_table(
            table_name,
            sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
            sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("handbook_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("handbooks.id", ondelete="CASCADE"), nullable=False),
            *extra_columns,
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
            sa.UniqueConstraint("user_id", "handbook_id", name=f"uq_{table_name}_user_handbook"),
        )
        op.create_index(f"ix_{table_name}_user_id", table_name, ["user_id"])
        op.create_index(f"ix_{table_name}_handbook_id", table_name, ["handbook_id"])


def downgrade() -> None:
    for table_name in ["notes", "bookmarks", "favorites", "ratings", "reading_progress"]:
        op.drop_table(table_name)
    op.drop_table("handbooks")
    op.drop_table("users")
    sa.Enum(name="handbookstatus").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="userrole").drop(op.get_bind(), checkfirst=True)
