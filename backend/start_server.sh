#!/bin/bash
# 启动 API 服务器

echo "🚀 启动 BookMaster API 服务器..."

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "⚠️  虚拟环境不存在，正在创建..."
    python3 -m venv venv
fi

# 激活虚拟环境
source venv/bin/activate

# 检查依赖
if [ ! -f "venv/installed" ]; then
    echo "📦 安装依赖..."
    pip install -r requirements.txt
    touch venv/installed
fi

# 启动服务
echo "✅ 启动 FastAPI 应用..."
python app.py

