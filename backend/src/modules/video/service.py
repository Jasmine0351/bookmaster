"""
视频生成服务
"""
import uuid
from typing import Dict, Any, Optional
from sqlalchemy import select
from src.models import VideoTask, TaskStatus
from src.config.database import AsyncSessionLocal
from src.schemas import VideoType
from .tasks import generate_video_task
import logging

logger = logging.getLogger(__name__)


class VideoService:
    """视频服务类"""
    
    async def create_video_task(
        self,
        user_id: str,
        book_name: str,
        video_type: VideoType,
        author: Optional[str] = None,
        ip_name: Optional[str] = None,
        text: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        创建视频生成任务（支持3种视频类型）
        
        Args:
            user_id: 用户ID
            book_name: 书籍名称
            video_type: 视频类型（three_min_intro/book_speaks/golden_quote）
            author: 作者名称
            ip_name: 自媒体IP名称（技能3需要）
            text: 文案内容（技能3需要）
            
        Returns:
            任务信息
        """
        # 参数校验
        if video_type == VideoType.BOOK_SPEAKS:
            if not ip_name:
                raise ValueError("生成'假如书籍会说话'视频需要提供ip_name（自媒体名称）")
            if not text:
                logger.warning("未提供文案，将尝试从searchBooks获取")
        
        task_id = str(uuid.uuid4())
        
        # 保存任务到数据库
        async with AsyncSessionLocal() as session:
            task = VideoTask(
                id=task_id,
                user_id=user_id,
                book_name=book_name,
                author=author,
                status=TaskStatus.PENDING
            )
            session.add(task)
            await session.commit()
            await session.refresh(task)
        
        # 推送到 Celery 队列（传入视频类型和完整参数）
        generate_video_task.delay(
            task_id=task_id,
            book_name=book_name,
            video_type=video_type.value,
            author=author,
            user_id=user_id,
            ip_name=ip_name,
            text=text
        )
        
        logger.info(f"Video task {task_id} created for user {user_id}, type: {video_type.value}")
        
        return {
            "task_id": task_id,
            "status": TaskStatus.PENDING.value,
            "message": f"视频生成任务已创建（类型：{video_type.value}），请稍后查询结果"
        }
    
    async def get_task_status(self, task_id: str) -> Dict[str, Any]:
        """
        查询任务状态
        
        Args:
            task_id: 任务ID
            
        Returns:
            任务状态信息
        """
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(VideoTask).where(VideoTask.id == task_id)
            )
            task = result.scalar_one_or_none()
            
            if not task:
                raise ValueError(f"Task {task_id} not found")
            
            return {
                "task_id": task.id,
                "status": task.status.value,
                "result_url": task.result_url,
                "error_msg": task.error_msg,
                "created_at": task.created_at.isoformat() if task.created_at else None,
                "updated_at": task.updated_at.isoformat() if task.updated_at else None
            }
    
    async def get_user_tasks(
        self,
        user_id: str,
        limit: int = 10
    ) -> list:
        """
        获取用户的视频任务列表
        
        Args:
            user_id: 用户ID
            limit: 返回数量限制
            
        Returns:
            任务列表
        """
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(VideoTask)
                .where(VideoTask.user_id == user_id)
                .order_by(VideoTask.created_at.desc())
                .limit(limit)
            )
            tasks = result.scalars().all()
            
            return [
                {
                    "task_id": task.id,
                    "book_name": task.book_name,
                    "author": task.author,
                    "status": task.status.value,
                    "result_url": task.result_url,
                    "created_at": task.created_at.isoformat() if task.created_at else None
                }
                for task in tasks
            ]


# 创建服务实例
video_service = VideoService()
