#!/bin/bash
# 启动 Celery Worker

echo "🔧 启动 Celery Worker..."

# 激活虚拟环境
source venv/bin/activate

# 启动 Worker
echo "✅ 启动 Celery Worker（处理视频生成等异步任务）..."
celery -A worker.celery_app worker --loglevel=info --concurrency=4 --pool=solo

