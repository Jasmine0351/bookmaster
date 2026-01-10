"""
Celery 配置
"""
from celery import Celery
from src.config.settings import settings

# 创建 Celery 应用
celery_app = Celery(
    "bookmaster",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=["src.modules.video.tasks"]  # 导入任务模块
)

# Celery 配置
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Shanghai",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300,  # 5分钟超时
    worker_prefetch_multiplier=1,  # 每次只取一个任务
    worker_max_tasks_per_child=50,  # 每个 worker 处理50个任务后重启
)

