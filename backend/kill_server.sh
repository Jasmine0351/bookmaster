#!/bin/bash

# 杀死占用8000端口的进程脚本

echo "========================================="
echo "  查找占用8000端口的进程"
echo "========================================="
echo ""

# 方法1: 使用lsof查找进程ID
PIDS=$(lsof -ti:8000 2>/dev/null)

if [ -z "$PIDS" ]; then
    echo "✅ 没有发现占用8000端口的进程"
    exit 0
fi

echo "🔍 找到以下进程占用8000端口:"
echo ""

# 显示进程详情
for PID in $PIDS; do
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    ps -p $PID -o pid,user,command,etime 2>/dev/null || echo "进程 $PID 可能已结束"
    echo ""
done

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# 询问是否杀死
read -p "是否杀死这些进程？(y/n): " -n 1 -r
echo ""

if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "正在杀死进程..."
    for PID in $PIDS; do
        kill -9 $PID 2>/dev/null && echo "✅ 已杀死进程 $PID" || echo "❌ 无法杀死进程 $PID（可能已结束）"
    done
    
    sleep 1
    
    # 再次检查
    REMAINING=$(lsof -ti:8000 2>/dev/null)
    if [ -z "$REMAINING" ]; then
        echo ""
        echo "✅ 所有进程已成功终止，8000端口已释放"
    else
        echo ""
        echo "⚠️  仍有进程占用8000端口: $REMAINING"
        echo "尝试强制杀死..."
        for PID in $REMAINING; do
            kill -9 $PID 2>/dev/null
        done
        sleep 1
        if [ -z "$(lsof -ti:8000 2>/dev/null)" ]; then
            echo "✅ 强制杀死成功"
        else
            echo "❌ 仍有进程无法杀死，请手动检查"
        fi
    fi
else
    echo "取消操作"
fi

echo ""

