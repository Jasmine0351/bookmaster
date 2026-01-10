"""
Celery Worker 入口
用于处理异步任务（视频生成等）
"""
from src.core.celery_app import celery_app
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# 导入所有任务模块（确保任务被注册）
from src.modules.video.tasks import generate_video_task

logger.info("Celery worker initialized")

# 启动 Worker 的命令：
# celery -A worker.celery_app worker --loglevel=info --concurrency=4

if __name__ == "__main__":
    celery_app.start()

