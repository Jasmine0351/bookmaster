#!/bin/bash
# 运行所有连接测试

echo "🧪 运行系统连接测试..."
echo ""

# 激活虚拟环境
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# 测试 Redis
echo "1️⃣  测试 Redis 连接"
python scripts/test_redis.py
REDIS_STATUS=$?
echo ""

# 测试数据库
echo "2️⃣  测试数据库连接"
python scripts/test_database.py
DB_STATUS=$?
echo ""

# 测试 Coze API
echo "3️⃣  测试 Coze API 连接"
python scripts/test_coze.py
COZE_STATUS=$?
echo ""

# 汇总结果
echo "=========================================="
echo "📊 测试结果汇总"
echo "=========================================="

if [ $REDIS_STATUS -eq 0 ]; then
    echo "✅ Redis: 通过"
else
    echo "❌ Redis: 失败"
fi

if [ $DB_STATUS -eq 0 ]; then
    echo "✅ 数据库: 通过"
else
    echo "❌ 数据库: 失败"
fi

if [ $COZE_STATUS -eq 0 ]; then
    echo "✅ Coze API: 通过"
else
    echo "❌ Coze API: 失败"
fi

echo "=========================================="

# 如果所有测试都通过
if [ $REDIS_STATUS -eq 0 ] && [ $DB_STATUS -eq 0 ] && [ $COZE_STATUS -eq 0 ]; then
    echo "🎉 所有测试通过！系统就绪。"
    exit 0
else
    echo "⚠️  部分测试失败，请检查配置。"
    exit 1
fi

