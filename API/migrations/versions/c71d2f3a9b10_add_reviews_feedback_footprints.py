"""add review reply, feedback and footprints

Revision ID: c71d2f3a9b10
Revises: a60acb0ae98a
Create Date: 2026-11-03 10:20:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c71d2f3a9b10'
down_revision: Union[str, Sequence[str], None] = 'a60acb0ae98a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        'feedbacks',
        sa.Column('id', sa.String(length=32), nullable=False),
        sa.Column('user_id', sa.String(length=32), nullable=False),
        sa.Column('name', sa.String(length=64), nullable=False),
        sa.Column('contact', sa.String(length=64), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('reply', sa.Text(), nullable=False),
        sa.Column('status', sa.String(length=16), nullable=False),
        sa.Column('created_at', sa.String(length=32), nullable=False),
        sa.Column('handled_at', sa.String(length=32), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_feedbacks_status'), 'feedbacks', ['status'], unique=False)
    op.create_index(op.f('ix_feedbacks_user_id'), 'feedbacks', ['user_id'], unique=False)

    op.create_table(
        'footprints',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_id', sa.String(length=32), nullable=False),
        sa.Column('goods_id', sa.String(length=32), nullable=False),
        sa.Column('viewed_at', sa.String(length=32), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id', 'goods_id', name='uq_footprint_user_goods'),
    )
    op.create_index(op.f('ix_footprints_goods_id'), 'footprints', ['goods_id'], unique=False)
    op.create_index(op.f('ix_footprints_user_id'), 'footprints', ['user_id'], unique=False)

    op.add_column(
        'goods_reviews',
        sa.Column('reply', sa.String(length=500), nullable=False, server_default=''),
    )
    op.add_column(
        'goods_reviews',
        sa.Column('replied_at', sa.String(length=32), nullable=False, server_default=''),
    )
    op.add_column(
        'goods_reviews',
        sa.Column('status', sa.String(length=16), nullable=False, server_default='visible'),
    )
    op.create_index(op.f('ix_goods_reviews_status'), 'goods_reviews', ['status'], unique=False)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(op.f('ix_goods_reviews_status'), table_name='goods_reviews')
    op.drop_column('goods_reviews', 'status')
    op.drop_column('goods_reviews', 'replied_at')
    op.drop_column('goods_reviews', 'reply')
    op.drop_index(op.f('ix_footprints_user_id'), table_name='footprints')
    op.drop_index(op.f('ix_footprints_goods_id'), table_name='footprints')
    op.drop_table('footprints')
    op.drop_index(op.f('ix_feedbacks_user_id'), table_name='feedbacks')
    op.drop_index(op.f('ix_feedbacks_status'), table_name='feedbacks')
    op.drop_table('feedbacks')
