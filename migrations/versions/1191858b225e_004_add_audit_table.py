"""004_add_audit_table

Revision ID: 1191858b225e
Revises: 89509bdc3791
Create Date: 2026-12-17 21:25:12.298907

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '1191858b225e'
down_revision: Union[str, Sequence[str], None] = '89509bdc3791'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.create_table(
        'audit_log',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('app_user.id'), nullable=True),
        sa.Column('action', sa.String(50), nullable=False),
        sa.Column('table_name', sa.String(50), nullable=False),
        sa.Column('record_id', sa.Integer(), nullable=True),
        sa.Column('old_value', sa.Text(), nullable=True),
        sa.Column('new_value', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
    )
    op.create_index('idx_audit_created', 'audit_log', ['created_at'])
    op.create_index('idx_audit_user', 'audit_log', ['user_id'])

def downgrade():
    op.drop_index('idx_audit_user', 'audit_log')
    op.drop_index('idx_audit_created', 'audit_log')
    op.drop_table('audit_log')
