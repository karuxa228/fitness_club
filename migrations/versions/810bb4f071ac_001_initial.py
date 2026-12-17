"""initial schema

Revision ID: 810bb4f071ac
Revises: 
Create Date: 2026-12-17

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '810bb4f071ac'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema.

    Создаёт все таблицы из метаданных ORM, если их ещё нет.
    Не пытается удалять индексы/ограничения, поэтому безопасен
    для пустой контейнерной базы.
    """
    from app.models import Base

    bind = op.get_bind()
    Base.metadata.create_all(bind=bind)


def downgrade() -> None:
    """Downgrade schema.

    Удаляет все таблицы, если они есть. Использует IF EXISTS,
    чтобы откат не падал при отсутствии таблиц.
    """
    op.execute("DROP TABLE IF EXISTS audit_log CASCADE")
    op.execute("DROP TABLE IF EXISTS personal_training CASCADE")
    op.execute("DROP TABLE IF EXISTS class_enrollment CASCADE")
    op.execute("DROP TABLE IF EXISTS scheduled_class CASCADE")
    op.execute("DROP TABLE IF EXISTS trainer_specialization CASCADE")
    op.execute("DROP TABLE IF EXISTS visit CASCADE")
    op.execute("DROP TABLE IF EXISTS subscription_freeze CASCADE")
    op.execute("DROP TABLE IF EXISTS subscription CASCADE")
    op.execute("DROP TABLE IF EXISTS payment CASCADE")
    op.execute("DROP TABLE IF EXISTS trainer CASCADE")
    op.execute("DROP TABLE IF EXISTS client_card CASCADE")
    op.execute("DROP TABLE IF EXISTS client CASCADE")
    op.execute("DROP TABLE IF EXISTS direction CASCADE")
    op.execute("DROP TABLE IF EXISTS subscription_type CASCADE")
    op.execute("DROP TABLE IF EXISTS equipment CASCADE")
    op.execute("DROP TABLE IF EXISTS hall CASCADE")
    op.execute("DROP TABLE IF EXISTS club CASCADE")
    op.execute("DROP TABLE IF EXISTS app_user CASCADE")