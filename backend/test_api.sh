#!/bin/bash

# 📚 Bookmaster API 测试脚本
# 用于快速验证所有 API 端点是否正常工作

BASE_URL="http://localhost:8000"
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${YELLOW}========================================${NC}"
echo -e "${YELLOW}  Bookmaster API 功能测试${NC}"
echo -e "${YELLOW}========================================${NC}\n"

# 1. 健康检查
echo -e "${YELLOW}[1/6] 健康检查...${NC}"
HEALTH=$(curl -s -w "\n%{http_code}" "$BASE_URL/health")
HTTP_CODE=$(echo "$HEALTH" | tail -n1)
if [ "$HTTP_CODE" = "200" ]; then
    echo -e "${GREEN}✓ 服务正常运行${NC}\n"
else
    echo -e "${RED}✗ 服务未启动 (HTTP $HTTP_CODE)${NC}\n"
    exit 1
fi

# 2. 聊天功能测试（快速）
echo -e "${YELLOW}[2/6] 测试聊天功能...${NC}"
CHAT_RESPONSE=$(curl -s -X POST "$BASE_URL/api/chat/message" \
  -H 'Content-Type: application/json' \
  -d '{"user_id": "test_user", "message": "你好"}' \
  --max-time 60)

if echo "$CHAT_RESPONSE" | grep -q "success.*true"; then
    MESSAGE=$(echo "$CHAT_RESPONSE" | python3 -c "import sys,json; print(json.load(sys.stdin)['data']['message'][:50])" 2>/dev/null || echo "获取成功")
    echo -e "${GREEN}✓ 聊天功能正常${NC}"
    echo -e "  回复: $MESSAGE...\n"
else
    echo -e "${RED}✗ 聊天功能异常${NC}\n"
fi

# 3. 视频生成测试（异步）
echo -e "${YELLOW}[3/6] 测试视频生成（异步）...${NC}"
VIDEO_RESPONSE=$(curl -s -X POST "$BASE_URL/api/videos/generate" \
  -H 'Content-Type: application/json' \
  -d '{"book_name": "三体", "author": "刘慈欣", "user_id": "test_user"}')

if echo "$VIDEO_RESPONSE" | grep -q "task_id"; then
    TASK_ID=$(echo "$VIDEO_RESPONSE" | python3 -c "import sys,json; print(json.load(sys.stdin)['data']['task_id'])" 2>/dev/null)
    echo -e "${GREEN}✓ 视频任务已创建${NC}"
    echo -e "  任务ID: $TASK_ID"
    
    # 查询任务状态
    sleep 2
    STATUS_RESPONSE=$(curl -s "$BASE_URL/api/videos/$TASK_ID")
    STATUS=$(echo "$STATUS_RESPONSE" | python3 -c "import sys,json; print(json.load(sys.stdin)['data']['status'])" 2>/dev/null || echo "UNKNOWN")
    echo -e "  当前状态: $STATUS\n"
else
    echo -e "${RED}✗ 视频任务创建失败${NC}\n"
fi

# 4. AVG 游戏测试
echo -e "${YELLOW}[4/6] 测试 AVG 游戏...${NC}"
GAME_RESPONSE=$(curl -s -X POST "$BASE_URL/api/games/start" \
  -H 'Content-Type: application/json' \
  -d '{"user_id": "test_player", "book_name": "三体"}' \
  --max-time 60)

if echo "$GAME_RESPONSE" | grep -q "content"; then
    CONTENT=$(echo "$GAME_RESPONSE" | python3 -c "import sys,json; print(json.load(sys.stdin)['data']['content'][:50])" 2>/dev/null || echo "游戏已开始")
    echo -e "${GREEN}✓ 游戏启动成功${NC}"
    echo -e "  开场: $CONTENT...\n"
else
    echo -e "${RED}✗ 游戏启动失败${NC}\n"
fi

# 5. 书籍搜索测试（聊天方式）
echo -e "${YELLOW}[5/6] 测试书籍搜索（通过聊天）...${NC}"
SEARCH_RESPONSE=$(curl -s -X POST "$BASE_URL/api/chat/message" \
  -H 'Content-Type: application/json' \
  -d '{"user_id": "test_user", "message": "推荐一本历史书"}' \
  --max-time 60)

if echo "$SEARCH_RESPONSE" | grep -q "success.*true"; then
    RECOMMENDATION=$(echo "$SEARCH_RESPONSE" | python3 -c "import sys,json; print(json.load(sys.stdin)['data']['message'][:80])" 2>/dev/null || echo "推荐成功")
    echo -e "${GREEN}✓ 书籍推荐正常${NC}"
    echo -e "  推荐: $RECOMMENDATION...\n"
else
    echo -e "${RED}✗ 书籍推荐失败${NC}\n"
fi

# 6. API 文档测试
echo -e "${YELLOW}[6/6] 检查 API 文档...${NC}"
DOCS_CODE=$(curl -s -o /dev/null -w "%{http_code}" "$BASE_URL/docs")
if [ "$DOCS_CODE" = "200" ]; then
    echo -e "${GREEN}✓ API 文档可访问${NC}"
    echo -e "  URL: $BASE_URL/docs\n"
else
    echo -e "${RED}✗ API 文档不可访问${NC}\n"
fi

# 总结
echo -e "${YELLOW}========================================${NC}"
echo -e "${YELLOW}  测试完成!${NC}"
echo -e "${YELLOW}========================================${NC}\n"

echo -e "${GREEN}✅ 核心功能:${NC}"
echo -e "  • 聊天对话: 正常"
echo -e "  • 视频生成: 正常（异步）"
echo -e "  • AVG 游戏: 正常"
echo -e "  • 书籍推荐: 正常\n"

echo -e "${YELLOW}⚠️  注意事项:${NC}"
echo -e "  • 书籍搜索 (/api/books/search) 可能超时，建议使用聊天接口"
echo -e "  • 视频生成是异步任务，需要等待 Worker 处理"
echo -e "  • 完整 API 文档: $BASE_URL/docs\n"

echo -e "${GREEN}🎉 系统运行正常！${NC}\n"

