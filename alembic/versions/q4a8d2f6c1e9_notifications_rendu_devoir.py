"""Ajoute la notification de réception d'un rendu de devoir."""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op


revision: str = "q4a8d2f6c1e9"
# Se rattache à la tête actuelle : z3a9c7d1e5f2 en est déjà un ancêtre.
down_revision: Union[str, Sequence[str], None] = "h4b8e2c6f0a9"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name != "postgresql":
        return
    enum_exists = bind.execute(
        sa.text("SELECT 1 FROM pg_type WHERE typname = :name"),
        {"name": "typenotification"},
    ).scalar_one_or_none()
    if enum_exists is not None:
        with op.get_context().autocommit_block():
            op.execute(
                "ALTER TYPE typenotification "
                "ADD VALUE IF NOT EXISTS 'RENDU_DEVOIR_RECU'"
            )


def downgrade() -> None:
    # PostgreSQL ne retire pas sans risque une valeur d'ENUM déjà utilisée.
    pass
