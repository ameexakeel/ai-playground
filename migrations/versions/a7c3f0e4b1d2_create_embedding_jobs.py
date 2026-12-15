"""create embedding jobs

Revision ID: a7c3f0e4b1d2
Revises: d81aeb4920f4
Create Date: 2026-12-14 14:30:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a7c3f0e4b1d2'
down_revision: Union[str, Sequence[str], None] = 'd81aeb4920f4'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        'embedding_jobs',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('document_id', sa.UUID(), nullable=False),
        sa.Column('embedding_model', sa.String(length=100), nullable=False),
        sa.Column(
            'status',
            sa.Enum('PENDING', 'PROCESSING', 'COMPLETED', 'FAILED', 'RETRYING', name='embedding_job_status'),
            nullable=False,
        ),
        sa.Column('total_chunks', sa.Integer(), nullable=False),
        sa.Column('completed_chunks', sa.Integer(), nullable=False),
        sa.Column('failed_chunks', sa.Integer(), nullable=False),
        sa.Column('batch_size', sa.Integer(), nullable=False),
        sa.Column('retry_count', sa.Integer(), nullable=False),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('started_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('locked_by', sa.String(length=255), nullable=True),
        sa.Column('lease_expires_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('next_attempt_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['document_id'], ['documents.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(
        op.f('ix_embedding_jobs_document_id'), 'embedding_jobs', ['document_id'], unique=False,
    )
    op.create_index(
        'uq_active_embedding_job_per_document_model',
        'embedding_jobs',
        ['document_id', 'embedding_model'],
        unique=True,
        postgresql_where=sa.text("status IN ('PENDING', 'PROCESSING', 'RETRYING')"),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(
        'uq_active_embedding_job_per_document_model',
        table_name='embedding_jobs',
        postgresql_where=sa.text("status IN ('PENDING', 'PROCESSING', 'RETRYING')"),
    )
    op.drop_index(op.f('ix_embedding_jobs_document_id'), table_name='embedding_jobs')
    op.drop_table('embedding_jobs')
