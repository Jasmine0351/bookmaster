#!/bin/bash

# 快速杀死占用8000端口的进程（无需确认）

PORT=8000
PIDS=$(lsof -ti:$PORT 2>/dev/null)

if [ -z "$PIDS" ]; then
    echo "✅ 端口 $PORT 未被占用"
    exit 0
fi

echo "🔍 发现占用端口 $PORT 的进程: $PIDS"
echo "🔪 正在杀死进程..."

for PID in $PIDS; do
    kill -9 $PID 2>/dev/null && echo "✅ 已杀死进程 $PID"
done

sleep 1

REMAINING=$(lsof -ti:$PORT 2>/dev/null)
if [ -z "$REMAINING" ]; then
    echo "✅ 端口 $PORT 已释放"
else
    echo "⚠️  仍有进程占用，强制杀死..."
    echo "$REMAINING" | xargs kill -9 2>/dev/null
    sleep 1
    if [ -z "$(lsof -ti:$PORT 2>/dev/null)" ]; then
        echo "✅ 端口 $PORT 已释放"
    else
        echo "❌ 无法完全释放端口，请手动检查"
        exit 1
    fi
fi

