
"""create stories chapters and revisions

Revision ID: 39973b607357
Revises:
Create Date: 2026-11-29 11:18:15.023981

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '39973b607357'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""

    # Create stories table
    op.create_table(
        'stories',
        sa.Column('story_id', sa.UUID(), nullable=False),
        sa.Column('user_id', sa.UUID(), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('genre', sa.String(length=100), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True),
                  server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True),
                  server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('story_id')
    )

    op.create_index(
        op.f('ix_stories_user_id'),
        'stories',
        ['user_id'],
        unique=False
    )

    # Create chapters table
    op.create_table(
        'chapters',
        sa.Column('chapter_id', sa.UUID(), nullable=False),
        sa.Column('story_id', sa.UUID(), nullable=False),
        sa.Column('chapter_number', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True),
                  server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True),
                  server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(
            ['story_id'],
            ['stories.story_id'],
            ondelete='CASCADE'
        ),
        sa.PrimaryKeyConstraint('chapter_id'),
        sa.UniqueConstraint(
            'story_id',
            'chapter_number',
            name='uq_story_chapter_number'
        )
    )

    op.create_index(
        op.f('ix_chapters_story_id'),
        'chapters',
        ['story_id'],
        unique=False
    )

    # Create chapter revisions table
    op.create_table(
        'chapter_revisions',
        sa.Column('revision_id', sa.UUID(), nullable=False),
        sa.Column('chapter_id', sa.UUID(), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True),
                  server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(
            ['chapter_id'],
            ['chapters.chapter_id'],
            ondelete='CASCADE'
        ),
        sa.PrimaryKeyConstraint('revision_id')
    )

    op.create_index(
        op.f('ix_chapter_revisions_chapter_id'),
        'chapter_revisions',
        ['chapter_id'],
        unique=False
    )

    # Enable Row Level Security (RLS)
    op.execute("ALTER TABLE public.stories ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE public.chapters ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE public.chapter_revisions ENABLE ROW LEVEL SECURITY")


def downgrade() -> None:
    """Downgrade schema."""

    op.drop_index(
        op.f('ix_chapter_revisions_chapter_id'),
        table_name='chapter_revisions'
    )
    op.drop_table('chapter_revisions')

    op.drop_index(
        op.f('ix_chapters_story_id'),
        table_name='chapters'
    )
    op.drop_table('chapters')

    op.drop_index(
        op.f('ix_stories_user_id'),
        table_name='stories'
    )
    op.drop_table('stories')
