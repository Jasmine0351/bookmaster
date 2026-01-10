"""
视频生成 Celery 任务
这是核心的异步任务处理模块
"""
from src.core.celery_app import celery_app
from src.core.coze_client import coze_client
from src.config.settings import settings
from src.config.database import SessionLocal
from src.models import VideoTask, TaskStatus
import logging

logger = logging.getLogger(__name__)


@celery_app.task(name="generate_video_task", bind=True, max_retries=3)
def generate_video_task(
    self,
    task_id: str,
    book_name: str,
    video_type: str,
    author: str = None,
    user_id: str = "system",
    ip_name: str = None,
    text: str = None
):
    """
    异步生成视频任务（支持3种视频类型）
    
    Args:
        task_id: 任务ID
        book_name: 书籍名称
        video_type: 视频类型（three_min_intro/book_speaks/golden_quote）
        author: 作者名称
        user_id: 用户ID
        ip_name: 自媒体IP名称（技能3需要）
        text: 文案内容（技能3需要）
    """
    db = SessionLocal()
    
    try:
        # 1. 更新任务状态为处理中
        task = db.query(VideoTask).filter(VideoTask.id == task_id).first()
        if not task:
            logger.error(f"Task {task_id} not found")
            return
        
        task.status = TaskStatus.PROCESSING
        db.commit()
        
        logger.info(f"Starting video generation for task {task_id}, type: {video_type}")
        
        # 2. 根据视频类型选择工作流和参数
        if video_type == "three_min_intro":
            # 技能1：三分钟介绍书籍视频
            workflow_id = settings.coze_workflow_video_3min
            query = f"请为《{book_name}》（作者：{author}）生成一个三分钟的介绍视频"
            logger.info(f"使用技能1：三分钟介绍视频，工作流ID: {workflow_id}")
            
        elif video_type == "book_speaks":
            # 技能3：假如书籍会说话视频
            if not ip_name:
                raise ValueError("生成'假如书籍会说话'视频需要提供ip_name")
            workflow_id = settings.coze_workflow_video_speak
            query = f"我的抖音名称是{ip_name}，我要为《{book_name}》"
            if author:
                query += f"（作者：{author}）"
            query += "生成有意思的书籍说话视频"
            if text:
                query += f"，文案是：{text}"
            logger.info(f"使用技能3：假如书籍会说话视频，工作流ID: {workflow_id}")
            
        elif video_type == "golden_quote":
            # 技能6：书籍金句视频
            workflow_id = settings.coze_workflow_video_quote
            query = f"请为《{book_name}》制作书籍金句视频"
            logger.info(f"使用技能6：书籍金句视频，工作流ID: {workflow_id}")
            
        else:
            raise ValueError(f"不支持的视频类型: {video_type}")
        
        # 3. 调用 Coze Chat API（同步调用）
        import httpx
        
        logger.info(f"Calling Coze Bot: {query}")
        client = httpx.Client(timeout=180.0)
        response = client.post(
            f"{settings.coze_api_base_url}/chat",
            headers={
                "Authorization": f"Bearer {settings.coze_api_token}",
                "Content-Type": "application/json"
            },
            json={
                "bot_id": settings.coze_bot_roleplay,
                "user": user_id,
                "query": query,
                "stream": False
            }
        )
        response.raise_for_status()
        result = response.json()
        
        # 4. 解析 Coze 中国区响应
        if result.get("code") == 0:
            messages = result.get("messages", [])
            video_url = None
            reply_text = ""
            
            # 从消息中提取视频 URL 或回复文本
            for msg in messages:
                if msg.get("role") == "assistant" and msg.get("type") == "answer":
                    reply_text = msg.get("content", "")
                    # 尝试从回复中提取 URL（简单匹配）
                    import re
                    url_pattern = r'https?://[^\s<>"]+\.(?:mp4|avi|mov|MP4|AVI|MOV)'
                    urls = re.findall(url_pattern, reply_text)
                    if urls:
                        video_url = urls[0]
                    break
            
            # 如果没有找到视频 URL，将回复文本作为结果
            if not video_url:
                video_url = f"text:{reply_text[:200]}"  # 截取前200字符
                logger.warning(f"No video URL found in response, storing text: {video_url}")
        else:
            raise ValueError(f"Coze API 返回错误: {result.get('msg', 'Unknown error')}")
        
        # 5. 更新任务状态为完成
        task.status = TaskStatus.COMPLETED
        task.result_url = video_url
        db.commit()
        
        logger.info(f"Video generation completed for task {task_id}, type: {video_type}")
        
    except Exception as e:
        logger.error(f"Video generation failed for task {task_id}: {str(e)}")
        
        # 更新任务状态为失败
        task = db.query(VideoTask).filter(VideoTask.id == task_id).first()
        if task:
            task.status = TaskStatus.FAILED
            task.error_msg = str(e)
            db.commit()
        
        # 重试逻辑
        if self.request.retries < self.max_retries:
            raise self.retry(exc=e, countdown=60)  # 1分钟后重试
        
    finally:
        db.close()
