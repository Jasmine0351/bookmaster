# 🎮 文字大冒险游戏 Bug 修复报告

## 问题描述

游戏在 `start` 和 `action` 之间剧情不连贯，Bot 在第二回合会忘记游戏背景。

### 症状示例
- **开始游戏**: 返回《三体》相关的完整剧情
- **执行动作**: Bot 询问"请告诉我正在游玩哪本书"，完全忘记了上下文

## 根本原因

1. **`conversation_id` 未保存**: 在 `start_game` 中虽然获取了 `conversation_id`，但没有保存到 Redis state 中
2. **消息不明确**: `next_round` 中的消息没有包含书籍名称，仅依赖 `conversation_id`

## 解决方案

### 修复 1: 保存 conversation_id 到 Redis

**修改文件**: `src/modules/game/engine.py`

**修改前**:
```python
# 先初始化 state，再调用 API
initial_state = {
    "hp": 100,
    "round": 1,
    "history": [],
    "book_name": book_name
}
# 存入 Redis
await redis.setex(key, ttl, json.dumps(initial_state))

# 再调用 API
result = await coze_client.chat(...)
```

**修改后**:
```python
# 先调用 API 获取 conversation_id
result = await coze_client.chat(
    bot_id=settings.coze_workflow_avg_game,
    user_id=user_id,
    message=f"开始《{book_name}》的文字冒险游戏"
)

conversation_id = result.get("conversation_id", "")

# 初始化 state 时包含 conversation_id
initial_state = {
    "hp": 100,
    "round": 1,
    "history": [],
    "book_name": book_name,
    "conversation_id": conversation_id  # ✅ 关键修复
}

# 存入 Redis
await redis.setex(key, ttl, json.dumps(initial_state))
```

### 修复 2: 优化消息构造

**修改前**:
```python
message = f"我选择：{choice}（当前HP: {state['hp']}, 第{state['round']}回合）"
```

**修改后**:
```python
book_name = state.get("book_name", "")
current_hp = state.get("hp", 100)
current_round = state.get("round", 1)

# ✅ 包含完整上下文
message = f"继续《{book_name}》的文字冒险游戏。当前第{current_round}回合，HP: {current_hp}。我的选择是：{choice}"
```

## 测试结果

### 修复前
```
回合1: "你站在联合国大会的讲台上..." (三体相关)
回合2: "请告诉我正在游玩哪本书" ❌ 断裂
```

### 修复后
```
回合1: "你站在联合国大会的讲台上..." (三体相关)
回合2: "你站在冰封的湖面上，三体智子的警告..." ✅ 连贯
回合3: 继续三体相关剧情 ✅ 连贯
```

## 验证步骤

1. **开始游戏**:
```bash
curl -X POST 'http://localhost:8000/api/game/start' \
  -H 'Content-Type: application/json' \
  -d '{"user_id": "test", "book_name": "三体"}'
```

2. **执行动作**:
```bash
curl -X POST 'http://localhost:8000/api/game/action' \
  -H 'Content-Type: application/json' \
  -d '{"user_id": "test", "choice": "A"}'
```

3. **检查结果**: 
   - ✅ 剧情应包含与书籍相关的内容
   - ✅ HP 正常递减
   - ✅ 回合数正常递增
   - ✅ 不应出现"请告诉我哪本书"之类的询问

## 关键代码变更

### src/modules/game/engine.py

#### start_game 方法
```python
# Line 40-74
async def start_game(self, user_id: str, book_name: str):
    # ✅ 先调用 API
    result = await coze_client.chat(
        bot_id=settings.coze_workflow_avg_game,
        user_id=user_id,
        message=f"开始《{book_name}》的文字冒险游戏"
    )
    
    conversation_id = result.get("conversation_id", "")
    
    # ✅ 初始化时保存 conversation_id
    initial_state = {
        "hp": 100,
        "round": 1,
        "history": [],
        "book_name": book_name,
        "conversation_id": conversation_id  # 关键！
    }
    
    # 存入 Redis
    redis = await get_async_redis()
    await redis.setex(
        self._get_redis_key(user_id),
        self.redis_ttl,
        json.dumps(initial_state, ensure_ascii=False)
    )
    
    return {
        "content": result.get("message", ""),
        "hp": 100,
        "round": 1,
        "choices": ["选项A", "选项B", "选项C"],
        "game_over": False,
        "conversation_id": conversation_id
    }
```

#### next_round 方法
```python
# Line 100-110
state = json.loads(raw_data)

# ✅ 构造包含完整上下文的消息
book_name = state.get("book_name", "")
current_hp = state.get("hp", 100)
current_round = state.get("round", 1)

message = f"继续《{book_name}》的文字冒险游戏。当前第{current_round}回合，HP: {current_hp}。我的选择是：{choice}"

result = await coze_client.chat(
    bot_id=settings.coze_workflow_avg_game,
    user_id=user_id,
    message=message,
    conversation_id=state.get("conversation_id")  # 使用保存的 conversation_id
)
```

## 额外改进

### Redis State 结构
```json
{
  "hp": 100,
  "round": 1,
  "history": [],
  "book_name": "三体",
  "conversation_id": "abc123..."  // ✅ 新增字段
}
```

### 日志增强
```python
logger.info(f"Game started for user {user_id}, book: {book_name}, conversation_id: {conversation_id}")
```

## 影响范围

- ✅ `start_game`: 修改逻辑顺序，先调用 API 再保存 state
- ✅ `next_round`: 优化消息构造，包含书籍名称
- ✅ Redis state: 新增 `conversation_id` 字段
- ✅ 无破坏性变更，完全向后兼容

## 性能影响

- **无性能损失**: 修改仅涉及数据流重组，无额外 API 调用
- **响应时间**: 保持不变（15-30秒/回合）

## 后续优化建议

1. **从 Bot 响应提取 HP**: 目前固定减 5，可以解析 Bot 返回的 HP 值
2. **选项动态化**: 解析 Bot 返回的实际选项，而不是固定 ABC
3. **历史摘要优化**: 使用更智能的历史压缩算法
4. **错误恢复**: 如果 conversation_id 丢失，自动重新开始

---

**修复时间**: 2025-12-20  
**测试状态**: ✅ 通过  
**影响用户**: 所有使用文字大冒险功能的用户  
**优先级**: 🔴 高（影响核心体验）

