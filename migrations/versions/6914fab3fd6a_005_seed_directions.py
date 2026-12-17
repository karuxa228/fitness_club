"""005_seed_directions

Revision ID: 6914fab3fd6a
Revises: 1191858b225e
Create Date: 2026-12-17 21:25:44.772389

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '6914fab3fd6a'
down_revision: Union[str, Sequence[str], None] = '1191858b225e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.execute("""
        INSERT INTO direction (name, duration_min) VALUES
        ('Йога', 60),
        ('Пилатес', 50),
        ('Кроссфит', 45),
        ('Стретчинг', 40),
        ('Силовая тренировка', 60),
        ('Аэробика', 45)
        ON CONFLICT (name) DO NOTHING
    """)

def downgrade():
    op.execute("DELETE FROM direction WHERE name IN ('Йога', 'Пилатес', 'Кроссфит', 'Стретчинг', 'Силовая тренировка', 'Аэробика')")
