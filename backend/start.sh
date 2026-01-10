#!/bin/bash
# 完整的一键启动脚本 - 包含所有检查和初始化

echo "🎬 BookMaster 一键启动脚本"
echo "================================"
echo ""

# 颜色定义
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

# 错误处理
set -e
trap 'echo -e "${RED}❌ 启动失败，请检查错误信息${NC}"' ERR

# 1. 检查 Python
echo "1️⃣  检查 Python..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ 未找到 Python3，请先安装 Python 3.9+${NC}"
    exit 1
fi
PYTHON_VERSION=$(python3 --version)
echo -e "${GREEN}✅ $PYTHON_VERSION${NC}"
echo ""

# 2. 检查并启动 Redis
echo "2️⃣  检查 Redis..."
if ! redis-cli ping > /dev/null 2>&1; then
    echo -e "${YELLOW}⚠️  Redis 未运行，尝试启动...${NC}"
    if [[ "$OSTYPE" == "darwin"* ]]; then
        brew services start redis 2>/dev/null || {
            echo -e "${RED}❌ 无法启动 Redis，请手动启动：brew services start redis${NC}"
            exit 1
        }
    else
        sudo systemctl start redis 2>/dev/null || {
            echo -e "${RED}❌ 无法启动 Redis，请手动启动：sudo systemctl start redis${NC}"
            exit 1
        }
    fi
    sleep 2
fi
if redis-cli ping > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Redis 运行正常${NC}"
else
    echo -e "${RED}❌ Redis 启动失败${NC}"
    exit 1
fi
echo ""

# 3. 检查并启动 PostgreSQL
echo "3️⃣  检查 PostgreSQL..."
if ! pg_isready > /dev/null 2>&1; then
    echo -e "${YELLOW}⚠️  PostgreSQL 未运行，尝试启动...${NC}"
    if [[ "$OSTYPE" == "darwin"* ]]; then
        brew services start postgresql@14 2>/dev/null || brew services start postgresql 2>/dev/null || {
            echo -e "${RED}❌ 无法启动 PostgreSQL，请手动启动：brew services start postgresql${NC}"
            exit 1
        }
    else
        sudo systemctl start postgresql 2>/dev/null || {
            echo -e "${RED}❌ 无法启动 PostgreSQL，请手动启动：sudo systemctl start postgresql${NC}"
            exit 1
        }
    fi
    sleep 2
fi
if pg_isready > /dev/null 2>&1; then
    echo -e "${GREEN}✅ PostgreSQL 运行正常${NC}"
else
    echo -e "${RED}❌ PostgreSQL 启动失败${NC}"
    exit 1
fi
echo ""

# 4. 创建并激活虚拟环境
echo "4️⃣  配置 Python 虚拟环境..."
if [ ! -d "venv" ]; then
    echo "创建虚拟环境..."
    python3 -m venv venv
fi
source venv/bin/activate
echo -e "${GREEN}✅ 虚拟环境已激活${NC}"
echo ""

# 5. 安装依赖
echo "5️⃣  安装 Python 依赖..."
if [ ! -f "venv/installed" ]; then
    pip install -q --upgrade pip
    pip install -q -r requirements.txt
    touch venv/installed
    echo -e "${GREEN}✅ 依赖安装完成${NC}"
else
    echo -e "${GREEN}✅ 依赖已安装（跳过）${NC}"
fi
echo ""

# 6. 检查数据库是否存在
echo "6️⃣  检查数据库..."
DB_EXISTS=$(psql postgres -tAc "SELECT 1 FROM pg_database WHERE datname='bookmaster'" 2>/dev/null || echo "")
if [ -z "$DB_EXISTS" ]; then
    echo "创建数据库 bookmaster..."
    psql postgres -c "CREATE DATABASE bookmaster;" 2>/dev/null || true
    psql postgres -c "CREATE USER bookmaster WITH PASSWORD 'bookmaster123';" 2>/dev/null || true
    psql postgres -c "GRANT ALL PRIVILEGES ON DATABASE bookmaster TO bookmaster;" 2>/dev/null || true
    echo -e "${GREEN}✅ 数据库创建成功${NC}"
else
    echo -e "${GREEN}✅ 数据库已存在${NC}"
fi
echo ""

# 7. 初始化数据库表
echo "7️⃣  初始化数据库表..."
if [ ! -f ".db_initialized" ]; then
    alembic upgrade head
    touch .db_initialized
    echo -e "${GREEN}✅ 数据库表初始化完成${NC}"
else
    echo -e "${GREEN}✅ 数据库表已初始化（跳过）${NC}"
fi
echo ""

# 8. 创建日志目录
mkdir -p logs

# 9. 在后台启动 Celery Worker
echo "8️⃣  启动 Celery Worker..."
celery -A worker.celery_app worker --loglevel=info --concurrency=4 --pool=solo > logs/worker.log 2>&1 &
WORKER_PID=$!
echo -e "${GREEN}✅ Worker 已启动 (PID: $WORKER_PID)${NC}"
echo ""

# 等待 Worker 启动
sleep 2

# 10. 启动 API 服务器
echo "9️⃣  启动 FastAPI 服务器..."
echo ""
echo -e "${BLUE}================================================${NC}"
echo -e "${GREEN}🎉 启动成功！${NC}"
echo -e "${BLUE}================================================${NC}"
echo -e "${GREEN}📖 API 文档: http://localhost:8000/docs${NC}"
echo -e "${GREEN}🏥 健康检查: http://localhost:8000/health${NC}"
echo -e "${BLUE}================================================${NC}"
echo ""
echo -e "${YELLOW}按 Ctrl+C 停止所有服务${NC}"
echo ""

# 捕获退出信号
trap "echo ''; echo '🛑 正在停止服务...'; kill $WORKER_PID 2>/dev/null; echo '✅ 服务已停止'; exit" INT TERM

# 启动 API 服务器
python app.py

# 清理
kill $WORKER_PID 2>/dev/null || true

