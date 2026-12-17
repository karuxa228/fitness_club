"""003_add_check_constraints

Revision ID: 89509bdc3791
Revises: 21e771ba8c34
Create Date: 2026-12-17 21:24:34.380140

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '89509bdc3791'
down_revision: Union[str, Sequence[str], None] = '21e771ba8c34'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.create_check_constraint('chk_subscription_type_duration', 'subscription_type', 'duration_days > 0')
    op.create_check_constraint('chk_subscription_type_price', 'subscription_type', 'price > 0')
    op.create_check_constraint('chk_subscription_dates', 'subscription', 'end_date > start_date')
    op.create_check_constraint('chk_hall_capacity', 'hall', 'capacity > 0')
    op.create_check_constraint('chk_scheduled_class_seats', 'scheduled_class', 'max_seats > 0')
    op.create_check_constraint('chk_payment_amount', 'payment', 'amount > 0')
    op.create_check_constraint('chk_personal_training_cost', 'personal_training', 'cost > 0')

def downgrade():
    op.drop_constraint('chk_personal_training_cost', 'personal_training', type_='check')
    op.drop_constraint('chk_payment_amount', 'payment', type_='check')
    op.drop_constraint('chk_scheduled_class_seats', 'scheduled_class', type_='check')
    op.drop_constraint('chk_hall_capacity', 'hall', type_='check')
    op.drop_constraint('chk_subscription_dates', 'subscription', type_='check')
    op.drop_constraint('chk_subscription_type_price', 'subscription_type', type_='check')
    op.drop_constraint('chk_subscription_type_duration', 'subscription_type', type_='check')
