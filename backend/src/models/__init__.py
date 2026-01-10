"""
数据库模型定义
"""
from sqlalchemy import Column, String, Integer, DateTime, Enum as SQLEnum, Text, JSON
from sqlalchemy.sql import func
from datetime import datetime
import enum
from src.config.database import Base


class TaskStatus(str, enum.Enum):
    """任务状态枚举"""
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class VideoTask(Base):
    """视频生成任务表"""
    __tablename__ = "video_tasks"
    
    id = Column(String, primary_key=True)
    user_id = Column(String, nullable=False, index=True)
    book_name = Column(String, nullable=False)
    author = Column(String, nullable=True)
    status = Column(SQLEnum(TaskStatus), default=TaskStatus.PENDING, nullable=False)
    result_url = Column(String, nullable=True)
    error_msg = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class GameSave(Base):
    """AVG 游戏存档表"""
    __tablename__ = "game_saves"
    
    id = Column(String, primary_key=True)
    user_id = Column(String, nullable=False, index=True)
    book_name = Column(String, nullable=False)
    hp = Column(Integer, nullable=False, default=100)
    round = Column(Integer, nullable=False, default=1)
    history = Column(JSON, nullable=True)  # 历史剧情摘要
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class ChatHistory(Base):
    """聊天历史记录表（可选）"""
    __tablename__ = "chat_history"
    
    id = Column(String, primary_key=True)
    user_id = Column(String, nullable=False, index=True)
    conversation_id = Column(String, nullable=False, index=True)
    role = Column(String, nullable=False)  # user or assistant
    content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

