#!/bin/bash
# 数据库初始化和迁移脚本

echo "🗄️  数据库初始化..."

# 激活虚拟环境
source venv/bin/activate

# 检查是否已初始化
if [ ! -d "alembic/versions" ] || [ -z "$(ls -A alembic/versions)" ]; then
    echo "📝 初始化 Alembic..."
    alembic init alembic 2>/dev/null || true
fi

# 运行迁移
echo "🔄 运行数据库迁移..."
alembic upgrade head

echo "✅ 数据库初始化完成！"

