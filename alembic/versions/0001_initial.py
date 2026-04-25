"""initial

Revision ID: 0001_initial
Revises: 
Create Date: 2026-03-26
"""
from alembic import op
import sqlalchemy as sa

revision = '0001_initial'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'organizers',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('name', sa.String(length=255), nullable=False, unique=True),
        sa.Column('website', sa.String(length=500), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
    )
    op.create_table(
        'tags',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('name', sa.String(length=100), nullable=False, unique=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
    )
    op.create_table(
        'hackathons',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('start_date', sa.Date(), nullable=True),
        sa.Column('end_date', sa.Date(), nullable=True),
        sa.Column('deadline', sa.Date(), nullable=True),
        sa.Column('location', sa.String(length=255), nullable=True),
        sa.Column('prize', sa.String(length=255), nullable=True),
        sa.Column('url', sa.String(length=1000), nullable=False),
        sa.Column('raw_source', sa.String(length=100), nullable=False),
        sa.Column('is_online', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.Column('organizer_id', sa.Integer(), sa.ForeignKey('organizers.id'), nullable=True),
        sa.UniqueConstraint('url', name='uq_hackathon_url'),
    )
    op.create_index('ix_hackathons_id', 'hackathons', ['id'])
    op.create_index('ix_hackathons_title', 'hackathons', ['title'])
    op.create_index('ix_hackathons_start_date', 'hackathons', ['start_date'])
    op.create_index('ix_hackathons_deadline', 'hackathons', ['deadline'])
    op.create_index('ix_hackathons_location', 'hackathons', ['location'])
    op.create_table(
        'hackathon_tag',
        sa.Column('hackathon_id', sa.Integer(), sa.ForeignKey('hackathons.id', ondelete='CASCADE'), primary_key=True),
        sa.Column('tag_id', sa.Integer(), sa.ForeignKey('tags.id', ondelete='CASCADE'), primary_key=True),
    )


def downgrade() -> None:
    op.drop_table('hackathon_tag')
    op.drop_index('ix_hackathons_location', table_name='hackathons')
    op.drop_index('ix_hackathons_deadline', table_name='hackathons')
    op.drop_index('ix_hackathons_start_date', table_name='hackathons')
    op.drop_index('ix_hackathons_title', table_name='hackathons')
    op.drop_index('ix_hackathons_id', table_name='hackathons')
    op.drop_table('hackathons')
    op.drop_table('tags')
    op.drop_table('organizers')
