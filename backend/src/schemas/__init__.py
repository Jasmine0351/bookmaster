"""
Pydantic 模型（请求/响应模式）
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class TaskStatus(str, Enum):
    """任务状态"""
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


# ============ 书籍相关 ============
class BookSearchRequest(BaseModel):
    """书籍搜索请求"""
    query: str = Field(..., description="搜索关键词")
    user_id: Optional[str] = Field(None, description="用户ID")


class BookInfo(BaseModel):
    """书籍信息"""
    title: str
    author: str
    summary: Optional[str] = None
    cover_url: Optional[str] = None
    rating: Optional[float] = None


class BookSearchResponse(BaseModel):
    """书籍搜索响应"""
    books: List[BookInfo]
    recommendation: Optional[str] = None


# ============ 视频相关 ============
class VideoType(str, Enum):
    """视频类型枚举"""
    THREE_MIN_INTRO = "three_min_intro"  # 技能1：三分钟介绍书籍视频
    BOOK_SPEAKS = "book_speaks"           # 技能3：假如书籍会说话视频
    GOLDEN_QUOTE = "golden_quote"         # 技能6：书籍金句视频


class VideoGenerateRequest(BaseModel):
    """视频生成请求"""
    video_type: VideoType = Field(..., description="视频类型")
    book_name: str = Field(..., description="书籍名称")
    author: Optional[str] = Field(None, description="作者名称")
    user_id: str = Field(..., description="用户ID")
    
    # 技能3专用参数
    ip_name: Optional[str] = Field(None, description="自媒体IP名称（仅技能3需要）")
    text: Optional[str] = Field(None, description="文案内容（仅技能3需要）")


class VideoTaskResponse(BaseModel):
    """视频任务响应"""
    task_id: str
    status: TaskStatus
    result_url: Optional[str] = None
    error_msg: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None


# ============ 游戏相关 ============
class GameStartRequest(BaseModel):
    """开始游戏请求"""
    book_name: str = Field(..., description="书籍名称")
    user_id: str = Field(..., description="用户ID")


class GameActionRequest(BaseModel):
    """游戏行动请求"""
    user_id: str = Field(..., description="用户ID")
    choice: str = Field(..., description="玩家选择")


class GameState(BaseModel):
    """游戏状态"""
    hp: int
    round: int
    book_name: str
    history: List[Dict[str, Any]] = []


class GameResponse(BaseModel):
    """游戏响应"""
    content: str
    hp: int
    round: int
    choices: Optional[List[str]] = None
    game_over: bool = False
    ending: Optional[str] = None


# ============ 聊天相关 ============
class ChatRequest(BaseModel):
    """聊天请求"""
    user_id: str = Field(..., description="用户ID")
    message: str = Field(..., description="用户消息")
    conversation_id: Optional[str] = Field(None, description="会话ID")


class ChatResponse(BaseModel):
    """聊天响应"""
    message: str
    conversation_id: str


# ============ 塔罗相关 ============
class TarotRequest(BaseModel):
    """塔罗占卜请求"""
    question: str = Field(..., description="占卜问题")
    user_id: Optional[str] = Field(None, description="用户ID")


class TarotResponse(BaseModel):
    """塔罗占卜响应"""
    cards: List[str]
    interpretation: str
    advice: Optional[str] = None


# ============ 通用响应 ============
class SuccessResponse(BaseModel):
    """成功响应"""
    success: bool = True
    message: str
    data: Optional[Any] = None


class ErrorResponse(BaseModel):
    """错误响应"""
    success: bool = False
    error: str
    detail: Optional[str] = None

