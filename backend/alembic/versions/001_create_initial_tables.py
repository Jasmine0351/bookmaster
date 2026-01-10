"""create initial tables

Revision ID: 001
Revises: 
Create Date: 2024-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 枚举类型在上面已经手动创建，这里跳过
    # task_status = postgresql.ENUM('PENDING', 'PROCESSING', 'COMPLETED', 'FAILED', name='taskstatus')
    # task_status.create(op.get_bind(), checkfirst=True)
    task_status = postgresql.ENUM('PENDING', 'PROCESSING', 'COMPLETED', 'FAILED', name='taskstatus', create_type=False)
    
    # 创建 video_tasks 表
    op.create_table(
        'video_tasks',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('user_id', sa.String(), nullable=False),
        sa.Column('book_name', sa.String(), nullable=False),
        sa.Column('author', sa.String(), nullable=True),
        sa.Column('status', task_status, nullable=False),
        sa.Column('result_url', sa.String(), nullable=True),
        sa.Column('error_msg', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_video_tasks_user_id', 'video_tasks', ['user_id'])
    
    # 创建 game_saves 表
    op.create_table(
        'game_saves',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('user_id', sa.String(), nullable=False),
        sa.Column('book_name', sa.String(), nullable=False),
        sa.Column('hp', sa.Integer(), nullable=False),
        sa.Column('round', sa.Integer(), nullable=False),
        sa.Column('history', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_game_saves_user_id', 'game_saves', ['user_id'])
    
    # 创建 chat_history 表
    op.create_table(
        'chat_history',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('user_id', sa.String(), nullable=False),
        sa.Column('conversation_id', sa.String(), nullable=False),
        sa.Column('role', sa.String(), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_chat_history_user_id', 'chat_history', ['user_id'])
    op.create_index('ix_chat_history_conversation_id', 'chat_history', ['conversation_id'])


def downgrade() -> None:
    op.drop_index('ix_chat_history_conversation_id', 'chat_history')
    op.drop_index('ix_chat_history_user_id', 'chat_history')
    op.drop_table('chat_history')
    
    op.drop_index('ix_game_saves_user_id', 'game_saves')
    op.drop_table('game_saves')
    
    op.drop_index('ix_video_tasks_user_id', 'video_tasks')
    op.drop_table('video_tasks')
    
    sa.Enum(name='taskstatus').drop(op.get_bind())
