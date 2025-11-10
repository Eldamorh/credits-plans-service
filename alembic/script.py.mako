"""Generic single-database configuration."""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql

def upgrade() -> None:
    pass

def downgrade() -> None:
    pass

