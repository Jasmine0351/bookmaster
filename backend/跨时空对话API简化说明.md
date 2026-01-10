# 🎭 跨时空对话API - 简化使用说明

## 📌 核心要点

**方案B已实现** - 后端自动管理角色信息，前端使用更简单！

---

## ✅ 开始对话（首次）

**端点**: `POST /api/roleplay/chat-with-character`

**请求**（需要提供角色信息）:
```json
{
  "user_id": "123",
  "book_title": "三体",
  "role_name": "叶文洁",
  "user_input": "你为什么要发送信号？"
}
```

**响应**:
```json
{
  "success": true,
  "data": {
    "response": "（叶文洁的回答）...",
    "conversation_id": "abc123...",
    "role_name": "叶文洁",
    "book_title": "三体",
    "is_roleplay_mode": true
  }
}
```

**重要**: 保存返回的 `conversation_id`！

---

## ✅ 继续对话（多轮）

**端点**: `POST /api/roleplay/continue-conversation`

### 🎉 推荐用法（只需3个字段）

```json
{
  "user_id": "123",
  "user_input": "你为什么发送信号",
  "conversation_id": "abc123..."
}
```

**✅ 只需这3个字段！`role_name` 和 `book_title` 会自动从Redis读取！**

---

## 📋 字段说明

### 必需字段（3个）

| 字段 | 说明 | 示例 |
|------|------|------|
| `user_id` | 用户ID | `"123"` |
| `user_input` | 用户输入的问题/对话内容 | `"你为什么发送信号"` |
| `conversation_id` | 会话ID（首次对话返回的） | `"abc123..."` |

### 可选字段（2个）

| 字段 | 说明 | 何时需要 |
|------|------|----------|
| `role_name` | 角色名称 | ⚠️ **通常不需要传**，后端会自动从Redis读取。只有在Redis失效（超过1小时）时才需要手动传递 |
| `book_title` | 书籍名称 | ⚠️ **通常不需要传**，后端会自动从Redis读取。只有在Redis失效（超过1小时）时才需要手动传递 |

---

## 🔄 工作原理

1. **首次对话** (`/chat-with-character`)
   - 前端提供：`user_id`, `book_title`, `role_name`, `user_input`
   - 后端自动保存：`role_name` 和 `book_title` 到Redis（有效期1小时）
   - 返回：`conversation_id`

2. **继续对话** (`/continue-conversation`)
   - 前端只需提供：`user_id`, `user_input`, `conversation_id`
   - 后端自动从Redis读取：`role_name` 和 `book_title`
   - 保持上下文连贯性

---

## 💻 前端代码示例

### JavaScript/TypeScript

```javascript
// 1. 开始对话
const startChat = async (userId, bookTitle, roleName, userInput) => {
  const response = await fetch('http://localhost:8000/api/roleplay/chat-with-character', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      user_id: userId,
      book_title: bookTitle,
      role_name: roleName,
      user_input: userInput
    })
  });
  
  const data = await response.json();
  return {
    conversationId: data.data.conversation_id,
    response: data.data.response
  };
};

// 2. 继续对话（简化版 - 只需要conversation_id！）
const continueChat = async (userId, conversationId, userInput) => {
  const response = await fetch('http://localhost:8000/api/roleplay/continue-conversation', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      user_id: userId,
      user_input: userInput,
      conversation_id: conversationId
      // ✅ 不需要传 role_name 和 book_title！
    })
  });
  
  const data = await response.json();
  return {
    conversationId: data.data.conversation_id,
    response: data.data.response
  };
};

// 使用示例
async function chatFlow() {
  // 开始对话
  const { conversationId } = await startChat(
    "user123",
    "三体",
    "叶文洁",
    "你为什么要发送信号？"
  );
  
  // 继续对话（只需conversation_id）
  const { response } = await continueChat(
    "user123",
    conversationId,
    "你后悔吗？"
  );
  
  // 继续对话（仍然只需conversation_id）
  const { response: response2 } = await continueChat(
    "user123",
    conversationId,
    "如果重来你会怎么做？"
  );
}
```

### Python

```python
import requests

BASE_URL = "http://localhost:8000"

# 1. 开始对话
def start_chat(user_id, book_title, role_name, user_input):
    response = requests.post(
        f"{BASE_URL}/api/roleplay/chat-with-character",
        json={
            "user_id": user_id,
            "book_title": book_title,
            "role_name": role_name,
            "user_input": user_input
        },
        timeout=60
    )
    data = response.json()
    return {
        "conversation_id": data["data"]["conversation_id"],
        "response": data["data"]["response"]
    }

# 2. 继续对话（简化版）
def continue_chat(user_id, conversation_id, user_input):
    response = requests.post(
        f"{BASE_URL}/api/roleplay/continue-conversation",
        json={
            "user_id": user_id,
            "user_input": user_input,
            "conversation_id": conversation_id
            # ✅ 不需要传 role_name 和 book_title！
        },
        timeout=60
    )
    data = response.json()
    return {
        "conversation_id": data["data"]["conversation_id"],
        "response": data["data"]["response"]
    }

# 使用示例
# 开始对话
result1 = start_chat("user123", "三体", "叶文洁", "你为什么要发送信号？")
conv_id = result1["conversation_id"]

# 继续对话（只需conversation_id）
result2 = continue_chat("user123", conv_id, "你后悔吗？")

# 继续对话（仍然只需conversation_id）
result3 = continue_chat("user123", result2["conversation_id"], "如果重来你会怎么做？")
```

---

## ❓ 常见问题

### Q1: 为什么Swagger文档中还显示`role_name`和`book_title`字段？

**A**: 这些字段显示为 **可选（optional）** 字段，目的是：
1. 在Redis失效时（超过1小时）可以手动传递作为备选
2. 兼容旧版本代码（如果之前保存了这些值，可以传递）

**但通常您不需要传递这些字段**，后端会自动从Redis读取！

### Q2: 什么时候需要手动传递`role_name`和`book_title`？

**A**: 只有在以下情况才需要：
- Redis中的上下文已过期（超过1小时）
- Redis服务异常
- 需要切换角色或书籍

### Q3: 如何确认后端自动读取了角色信息？

**A**: 检查响应中的`role_name`和`book_title`字段，如果后端成功从Redis读取，这些字段会被自动填充。

---

## 📊 完整API文档

查看完整的Swagger API文档：
```
http://localhost:8000/docs
```

在Swagger UI中：
- 必需字段会显示为红色星号（*）
- 可选字段会显示为灰色，并标注 `(optional)`
- 字段描述会说明"可选，不传则自动从Redis读取"

---

## ✅ 总结

**继续对话只需要3个字段**：
```json
{
  "user_id": "123",
  "user_input": "你为什么发送信号",
  "conversation_id": "xxx"
}
```

🎉 **就这么简单！**

