"""Initial schema for Macro-to-Micro Intelligence Lab.

Revision ID: 001_initial_schema
Revises:
Create Date: 2026-12-25 12:00:00+00:00
"""

from alembic import op
import sqlalchemy as sa

revision = "001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create all tables defined in SQLAlchemy metadata cleanly and portably
    # across PostgreSQL and SQLite.
    from app.database.session import Base
    import app.models  # noqa: F401

    bind = op.get_bind()
    Base.metadata.create_all(bind=bind)


def downgrade() -> None:
    from app.database.session import Base
    import app.models  # noqa: F401

    bind = op.get_bind()
    Base.metadata.drop_all(bind=bind)
