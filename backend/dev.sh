#!/bin/bash
# 开发环境一键启动脚本

echo "🎬 启动 BookMaster 开发环境..."

# 颜色定义
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 检查 Redis 是否运行
if ! redis-cli ping > /dev/null 2>&1; then
    echo "⚠️  Redis 未运行，请先启动 Redis："
    echo "   brew services start redis  (macOS)"
    echo "   或 sudo systemctl start redis (Linux)"
    exit 1
fi

# 检查 PostgreSQL 是否运行
if ! pg_isready > /dev/null 2>&1; then
    echo "⚠️  PostgreSQL 未运行，请先启动 PostgreSQL："
    echo "   brew services start postgresql  (macOS)"
    echo "   或 sudo systemctl start postgresql (Linux)"
    exit 1
fi

echo -e "${GREEN}✅ Redis 和 PostgreSQL 运行正常${NC}"

# 创建虚拟环境（如果不存在）
if [ ! -d "venv" ]; then
    echo "📦 创建虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
source venv/bin/activate

# 安装依赖
echo "📦 安装依赖..."
pip install -q -r requirements.txt

# 初始化数据库
if [ ! -f ".db_initialized" ]; then
    echo "🗄️  初始化数据库..."
    alembic upgrade head
    touch .db_initialized
fi

# 在后台启动 Celery Worker
echo -e "${BLUE}🔧 启动 Celery Worker...${NC}"
celery -A worker.celery_app worker --loglevel=info --concurrency=4 --pool=solo > logs/worker.log 2>&1 &
WORKER_PID=$!
echo "Worker PID: $WORKER_PID"

# 等待 Worker 启动
sleep 2

# 启动 API 服务器
echo -e "${BLUE}🚀 启动 API 服务器...${NC}"
echo -e "${GREEN}================================================${NC}"
echo -e "${GREEN}API 文档: http://localhost:8000/docs${NC}"
echo -e "${GREEN}================================================${NC}"
echo ""
echo "按 Ctrl+C 停止所有服务"

# 捕获退出信号，清理后台进程
trap "echo ''; echo '🛑 停止服务...'; kill $WORKER_PID 2>/dev/null; exit" INT TERM

# 启动 API 服务器
python app.py

# 如果 API 服务器退出，清理 Worker
kill $WORKER_PID 2>/dev/null

