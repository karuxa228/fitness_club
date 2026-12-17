"""002_add_indexes

Revision ID: 21e771ba8c34
Revises: 810bb4f071ac
Create Date: 2026-12-17 21:23:29.288042

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '21e771ba8c34'
down_revision: Union[str, Sequence[str], None] = '810bb4f071ac'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.create_index('idx_hall_club', 'hall', ['club_id'])
    op.create_index('idx_equipment_hall', 'equipment', ['hall_id'])
    op.create_index('idx_trainer_club', 'trainer', ['club_id'])
    op.create_index('idx_client_phone', 'client', ['phone'])
    op.create_index('idx_client_lastname', 'client', ['last_name'])
    op.create_index('idx_subscription_client', 'subscription', ['client_id'])
    op.create_index('idx_subscription_status', 'subscription', ['status'])
    op.create_index('idx_visit_client', 'visit', ['client_id'])
    op.create_index('idx_scheduled_class_start', 'scheduled_class', ['start_time'])
    op.create_index('idx_class_enrollment_class', 'class_enrollment', ['class_id'])

def downgrade():
    op.execute("DROP INDEX IF EXISTS idx_class_enrollment_class")
    op.execute("DROP INDEX IF EXISTS idx_scheduled_class_start")
    op.execute("DROP INDEX IF EXISTS idx_visit_client")
    op.execute("DROP INDEX IF EXISTS idx_subscription_status")
    op.execute("DROP INDEX IF EXISTS idx_subscription_client")
    op.execute("DROP INDEX IF EXISTS idx_client_lastname")
    op.execute("DROP INDEX IF EXISTS idx_client_phone")
    op.execute("DROP INDEX IF EXISTS idx_trainer_club")
    op.execute("DROP INDEX IF EXISTS idx_equipment_hall")
    op.execute("DROP INDEX IF EXISTS idx_hall_club")