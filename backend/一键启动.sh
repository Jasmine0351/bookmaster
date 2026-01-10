#!/bin/bash
# 一步启动脚本 - 适合首次使用

echo "🚀 BookMaster 首次启动向导"
echo ""
echo "此脚本将自动完成所有配置和启动"
echo ""

# 检查是否在项目目录
if [ ! -f "app.py" ]; then
    echo "❌ 请在项目根目录运行此脚本"
    exit 1
fi

# 1. 检查 Redis
echo "1️⃣  检查 Redis..."
if ! redis-cli ping > /dev/null 2>&1; then
    echo "⚠️  Redis 未运行，请先启动 Redis："
    echo "   macOS: brew services start redis"
    echo "   Linux: sudo systemctl start redis"
    exit 1
fi
echo "✅ Redis 正常"
echo ""

# 2. 检查 PostgreSQL
echo "2️⃣  检查 PostgreSQL..."
if ! net start | grep -q "postgresql"; then
    echo "⚠️  PostgreSQL 未运行，请先启动 PostgreSQL："
    echo "   macOS: brew services start postgresql@14"
    echo "   Linux: sudo systemctl start postgresql"
    exit 1
fi
echo "✅ PostgreSQL 正常"
echo ""

# 3. 创建虚拟环境
echo "3️⃣  设置 Python 环境..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ 虚拟环境已创建"
else
    echo "✅ 虚拟环境已存在"
fi

source venv/bin/activate

# 4. 安装依赖
echo ""
echo "4️⃣  安装依赖..."
if [ ! -f "venv/installed" ]; then
    pip install -q --upgrade pip
    pip install -q -r requirements.txt
    touch venv/installed
    echo "✅ 依赖已安装"
else
    echo "✅ 依赖已安装（跳过）"
fi

# 5. 创建数据库
echo ""
echo "5️⃣  创建数据库..."
DB_EXISTS=$(psql postgres -tAc "SELECT 1 FROM pg_database WHERE datname='bookmaster'" 2>/dev/null || echo "")
if [ -z "$DB_EXISTS" ]; then
    psql postgres -c "CREATE DATABASE bookmaster;" 2>/dev/null || true
    psql postgres -c "CREATE USER bookmaster WITH PASSWORD 'bookmaster123';" 2>/dev/null || true
    psql postgres -c "GRANT ALL PRIVILEGES ON DATABASE bookmaster TO bookmaster;" 2>/dev/null || true
    echo "✅ 数据库已创建"
else
    echo "✅ 数据库已存在"
fi

# 6. 初始化表
echo ""
echo "6️⃣  初始化数据库表..."
if [ ! -f ".db_initialized" ]; then
    alembic upgrade head
    touch .db_initialized
    echo "✅ 数据库表已初始化"
else
    echo "✅ 数据库表已存在"
fi

# 7. 创建日志目录
mkdir -p logs

# 8. 启动服务
echo ""
echo "7️⃣  启动服务..."
echo ""
echo "================================"
echo "🎉 配置完成！正在启动服务..."
echo "================================"
echo ""

# 启动 Worker
celery -A worker.celery_app worker --loglevel=info --concurrency=4 --pool=solo > logs/worker.log 2>&1 &
WORKER_PID=$!
echo "✅ Celery Worker 已启动 (PID: $WORKER_PID)"

sleep 2

# 启动 API
echo "✅ FastAPI 服务器启动中..."
echo ""
echo "================================"
echo "🎊 启动完成！"
echo "================================"
echo ""
echo "📖 API 文档: http://localhost:8000/docs"
echo "🏥 健康检查: http://localhost:8000/health"
echo ""
echo "按 Ctrl+C 停止服务"
echo "================================"
echo ""

trap "echo ''; echo '🛑 停止服务...'; kill $WORKER_PID 2>/dev/null; echo '✅ 已停止'; exit" INT TERM

python app.py

kill $WORKER_PID 2>/dev/null || true

