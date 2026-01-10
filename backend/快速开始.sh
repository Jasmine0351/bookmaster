#!/bin/bash

echo "🚀 Bookmaster 快速启动脚本"
echo "================================"
echo ""

# 检查服务状态
echo "📋 检查必要服务..."

# 检查 PostgreSQL
if pg_isready > /dev/null 2>&1; then
    echo "✅ PostgreSQL 运行中"
else
    echo "❌ PostgreSQL 未运行，请先启动: sudo service postgresql start"
    exit 1
fi

# 检查 Redis
if redis-cli ping > /dev/null 2>&1; then
    echo "✅ Redis 运行中"
else
    echo "❌ Redis 未运行，请先启动: sudo service redis start"
    exit 1
fi

echo ""
echo "🔧 启动 Bookmaster 服务..."
echo ""

# 启动 API 服务器
echo "启动 API 服务器 (端口 8000)..."
nohup python app.py > logs/api.log 2>&1 &
API_PID=$!
echo "✅ API 服务器已启动 (PID: $API_PID)"

sleep 3

# 启动 Celery Worker
echo "启动 Celery Worker..."
nohup python -m celery -A worker.celery_app worker --loglevel=info --concurrency=4 --pool=solo > logs/worker.log 2>&1 &
WORKER_PID=$!
echo "✅ Celery Worker 已启动 (PID: $WORKER_PID)"

sleep 2

# 验证服务
echo ""
echo "🔍 验证服务状态..."
HEALTH=$(curl -s http://localhost:8000/health 2>/dev/null)
if echo "$HEALTH" | grep -q "ok"; then
    echo "✅ 服务健康检查通过"
else
    echo "❌ 服务健康检查失败"
    exit 1
fi

echo ""
echo "================================"
echo "🎉 Bookmaster 已成功启动！"
echo "================================"
echo ""
echo "📡 服务地址:"
echo "  - API 服务: http://localhost:8000"
echo "  - API 文档: http://localhost:8000/docs"
echo "  - ReDoc: http://localhost:8000/redoc"
echo ""
echo "📝 日志文件:"
echo "  - API 日志: tail -f logs/api.log"
echo "  - Worker 日志: tail -f logs/worker.log"
echo ""
echo "🧪 运行测试:"
echo "  ./test_api.sh"
echo ""
echo "🛑 停止服务:"
echo "  kill $API_PID $WORKER_PID"
echo ""
echo "💡 快速测试命令:"
echo '  curl -X POST http://localhost:8000/api/chat/message \'
echo '    -H "Content-Type: application/json" \'
echo '    -d '"'"'{"user_id": "test", "message": "你好"}'"'"
echo ""
