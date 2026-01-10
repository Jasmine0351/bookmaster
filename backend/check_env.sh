#!/bin/bash
# 环境检查脚本 - 运行前的完整检查

echo "🔍 BookMaster 环境检查"
echo "========================"
echo ""

# 颜色
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

ERRORS=0

# 1. Python
echo "1️⃣  检查 Python..."
if command -v python3 &> /dev/null; then
    VERSION=$(python3 --version)
    echo -e "${GREEN}✅ $VERSION${NC}"
else
    echo -e "${RED}❌ 未找到 Python3${NC}"
    echo "   安装: brew install python3  (macOS)"
    echo "   安装: sudo apt install python3  (Linux)"
    ERRORS=$((ERRORS+1))
fi
echo ""

# 2. Redis
echo "2️⃣  检查 Redis..."
if command -v redis-cli &> /dev/null; then
    if redis-cli ping > /dev/null 2>&1; then
        echo -e "${GREEN}✅ Redis 运行正常${NC}"
    else
        echo -e "${YELLOW}⚠️  Redis 已安装但未运行${NC}"
        echo "   启动: brew services start redis  (macOS)"
        echo "   启动: sudo systemctl start redis  (Linux)"
    fi
else
    echo -e "${RED}❌ 未找到 Redis${NC}"
    echo "   安装: brew install redis  (macOS)"
    echo "   安装: sudo apt install redis  (Linux)"
    ERRORS=$((ERRORS+1))
fi
echo ""

# 3. PostgreSQL
echo "3️⃣  检查 PostgreSQL..."
if command -v psql &> /dev/null; then
    if pg_isready > /dev/null 2>&1; then
        echo -e "${GREEN}✅ PostgreSQL 运行正常${NC}"
        
        # 检查数据库是否存在
        DB_EXISTS=$(psql postgres -tAc "SELECT 1 FROM pg_database WHERE datname='bookmaster'" 2>/dev/null || echo "")
        if [ -n "$DB_EXISTS" ]; then
            echo -e "${GREEN}   ✅ 数据库 bookmaster 已存在${NC}"
        else
            echo -e "${YELLOW}   ⚠️  数据库 bookmaster 不存在（将自动创建）${NC}"
        fi
    else
        echo -e "${YELLOW}⚠️  PostgreSQL 已安装但未运行${NC}"
        echo "   启动: brew services start postgresql@14  (macOS)"
        echo "   启动: sudo systemctl start postgresql  (Linux)"
    fi
else
    echo -e "${RED}❌ 未找到 PostgreSQL${NC}"
    echo "   安装: brew install postgresql@14  (macOS)"
    echo "   安装: sudo apt install postgresql  (Linux)"
    ERRORS=$((ERRORS+1))
fi
echo ""

# 4. 虚拟环境
echo "4️⃣  检查虚拟环境..."
if [ -d "venv" ]; then
    echo -e "${GREEN}✅ 虚拟环境已创建${NC}"
    if [ -f "venv/installed" ]; then
        echo -e "${GREEN}   ✅ 依赖已安装${NC}"
    else
        echo -e "${YELLOW}   ⚠️  依赖未安装（将自动安装）${NC}"
    fi
else
    echo -e "${YELLOW}⚠️  虚拟环境未创建（将自动创建）${NC}"
fi
echo ""

# 5. 配置文件
echo "5️⃣  检查配置文件..."
if [ -f ".env" ]; then
    echo -e "${GREEN}✅ .env 文件存在${NC}"
    
    # 检查关键配置
    if grep -q "pat_rEGcxAbseErwuacIzZdXJioCKKeRV9AS4jy6HiXyakLmXFTHTDWUmbtWc8iNTeyu" .env; then
        echo -e "${GREEN}   ✅ Coze API Token 已配置${NC}"
    else
        echo -e "${YELLOW}   ⚠️  Coze API Token 可能未配置${NC}"
    fi
    
    if grep -q "7574345581876133914" .env; then
        echo -e "${GREEN}   ✅ Bot ID 已配置${NC}"
    else
        echo -e "${YELLOW}   ⚠️  Bot ID 可能未配置${NC}"
    fi
else
    echo -e "${RED}❌ .env 文件不存在${NC}"
    echo "   项目应该已包含 .env 文件"
    ERRORS=$((ERRORS+1))
fi
echo ""

# 6. 数据库表
echo "6️⃣  检查数据库表..."
if [ -f ".db_initialized" ]; then
    echo -e "${GREEN}✅ 数据库表已初始化${NC}"
else
    echo -e "${YELLOW}⚠️  数据库表未初始化（将自动初始化）${NC}"
fi
echo ""

# 总结
echo "========================"
if [ $ERRORS -eq 0 ]; then
    echo -e "${GREEN}🎉 环境检查完成！可以启动项目。${NC}"
    echo ""
    echo "运行以下命令启动："
    echo "  chmod +x start.sh"
    echo "  ./start.sh"
else
    echo -e "${RED}⚠️  发现 $ERRORS 个错误，请先解决。${NC}"
fi
echo "========================"

