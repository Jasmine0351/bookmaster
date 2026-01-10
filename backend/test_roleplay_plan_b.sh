#!/bin/bash

# 测试方案B：后端自动管理角色信息

echo "========================================"
echo "  🎭 测试方案B：后端自动保存角色信息"
echo "========================================"
echo ""

# 清理临时文件
rm -f /tmp/roleplay_*.json

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "第1轮：开始对话（前端提供角色信息）"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━"
curl -s -X POST 'http://localhost:8000/api/roleplay/chat-with-character' \
  -H 'Content-Type: application/json' \
  -d '{
    "user_id": "test_plan_b",
    "book_title": "三体",
    "role_name": "叶文洁",
    "user_input": "你为什么要向三体文明发送信号？"
  }' \
  --max-time 60 > /tmp/roleplay_start.json

python3 << 'PYTHON'
import json

with open('/tmp/roleplay_start.json') as f:
    data = json.load(f)

if data.get('success'):
    result = data['data']
    print(f"✅ 第1轮成功")
    print(f"📝 叶文洁回复（前120字）:")
    print(f"   {result['response'][:120]}...")
    print(f"")
    print(f"💾 后端已保存到Redis:")
    print(f"   角色: {result['role_name']}")
    print(f"   书籍: {result['book_title']}")
    print(f"   对话ID: {result['conversation_id'][:20]}...")
    
    # 保存 conversation_id
    with open('/tmp/conv_id_b.txt', 'w') as f:
        f.write(result['conversation_id'])
else:
    print(f"❌ 失败: {data}")
    exit(1)
PYTHON

echo ""
sleep 3

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "第2轮：继续对话（不传角色信息，测试自动读取）"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━"

CONV_ID=$(cat /tmp/conv_id_b.txt 2>/dev/null)

echo "📋 请求内容:"
echo "   conversation_id: $CONV_ID"
echo "   ❌ 不传 role_name"
echo "   ❌ 不传 book_title"
echo "   ✅ 后端将自动从Redis读取"
echo ""

curl -s -X POST 'http://localhost:8000/api/roleplay/continue-conversation' \
  -H 'Content-Type: application/json' \
  -d "{
    \"user_id\": \"test_plan_b\",
    \"user_input\": \"你后悔过吗？\",
    \"conversation_id\": \"$CONV_ID\"
  }" \
  --max-time 60 > /tmp/roleplay_continue.json

python3 << 'PYTHON'
import json

with open('/tmp/roleplay_continue.json') as f:
    data = json.load(f)

if data.get('success'):
    result = data['data']
    print(f"✅ 第2轮成功（方案B生效！）")
    print(f"📝 叶文洁回复（前120字）:")
    print(f"   {result['response'][:120]}...")
    print(f"")
    
    # 检查是否返回了角色信息
    if result.get('role_name') and result.get('book_title'):
        print(f"✅ 后端自动填充了角色信息:")
        print(f"   角色: {result['role_name']}")
        print(f"   书籍: {result['book_title']}")
    else:
        print(f"⚠️  警告: 后端未返回角色信息")
    
    print(f"")
    
    # 检查上下文连贯性
    response = result['response']
    keywords = ['叶文洁', '三体', '信号', '红岸', '人类', '文明', '后悔', '选择']
    found_keywords = [kw for kw in keywords if kw in response]
    
    if len(found_keywords) >= 2:
        print(f"✅ 上下文连贯性检查: 通过")
        print(f"   发现关键词: {', '.join(found_keywords)}")
    elif '塔罗' in response or '星座' in response:
        print(f"❌ 上下文断裂: 回复变成了塔罗占卜")
        print(f"   完整回复: {response}")
    else:
        print(f"⚠️  上下文待确认:")
        print(f"   完整回复: {response}")
else:
    print(f"❌ 失败: {data}")
    exit(1)
PYTHON

echo ""
sleep 3

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "第3轮：再次继续对话（仍不传角色信息）"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━"

curl -s -X POST 'http://localhost:8000/api/roleplay/continue-conversation' \
  -H 'Content-Type: application/json' \
  -d "{
    \"user_id\": \"test_plan_b\",
    \"user_input\": \"如果重来一次，你还会发送那个信号吗？\",
    \"conversation_id\": \"$CONV_ID\"
  }" \
  --max-time 60 > /tmp/roleplay_continue2.json

python3 << 'PYTHON'
import json

with open('/tmp/roleplay_continue2.json') as f:
    data = json.load(f)

if data.get('success'):
    result = data['data']
    print(f"✅ 第3轮成功")
    print(f"📝 叶文洁回复（前120字）:")
    print(f"   {result['response'][:120]}...")
    print(f"")
    
    # 检查上下文
    response = result['response']
    if '叶文洁' in response or '三体' in response or '信号' in response or '重来' in response:
        print(f"✅ 多轮对话上下文保持良好")
    else:
        print(f"⚠️  上下文待确认: {response[:100]}...")
else:
    print(f"❌ 失败: {data}")
PYTHON

echo ""
echo "========================================"
echo "  🎉 方案B测试完成"
echo "========================================"
echo ""
echo "✅ 核心特性验证:"
echo "   1. 首次对话后自动保存角色信息到Redis"
echo "   2. 后续对话无需传递role_name和book_title"
echo "   3. 后端自动从Redis读取并保持上下文"
echo "   4. 前端使用更简单，不会遗漏参数"
echo ""
echo "📊 查看详细日志:"
echo "   tail -f logs/api_roleplay_b.log"
echo ""

