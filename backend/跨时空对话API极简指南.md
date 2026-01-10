# 🎉 跨时空对话API - 极简使用指南

## 📌 最简单的用法

### 1️⃣ 开始对话

```json
POST /api/roleplay/chat-with-character
{
  "user_id": "123",
  "book_title": "三体",
  "role_name": "叶文洁",
  "user_input": "你好"
}
```

### 2️⃣ 继续对话（只需2个字段！）

```json
POST /api/roleplay/continue-conversation
{
  "user_id": "123",
  "user_input": "你为什么发送信号"
}
```

**✅ 就这么简单！**

- ❌ 不需要 `conversation_id` - 后端自动管理
- ❌ 不需要 `role_name` - 后端自动从Redis读取
- ❌ 不需要 `book_title` - 后端自动从Redis读取

---

## 🔄 工作原理

### 步骤1: 开始对话
```
前端 → 后端：提供 user_id, book_title, role_name, user_input
后端自动保存：
  • 角色信息（role_name, book_title）→ Redis
  • 用户活跃对话ID（conversation_id）→ Redis
  • 有效期：1小时
```

### 步骤2: 继续对话
```
前端 → 后端：只提供 user_id, user_input
后端自动读取：
  • conversation_id ← 从 Redis 读取该用户的活跃对话
  • role_name, book_title ← 从 Redis 读取对话上下文
后端自动构造：
  • "继续与《三体》中的叶文洁对话：你为什么发送信号"
发送给Coze Bot → 获得连贯回复
```

---

## 💻 前端代码示例

### JavaScript/TypeScript

```javascript
// 1. 开始对话
async function startChat(userId, bookTitle, roleName, userInput) {
  const response = await fetch('/api/roleplay/chat-with-character', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      user_id: userId,
      book_title: bookTitle,
      role_name: roleName,
      user_input: userInput
    })
  });
  return await response.json();
}

// 2. 继续对话 - 极简！
async function continueChat(userId, userInput) {
  const response = await fetch('/api/roleplay/continue-conversation', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      user_id: userId,
      user_input: userInput
      // ✅ 只需要2个字段！
    })
  });
  return await response.json();
}

// 使用示例
async function chatExample() {
  const userId = "user123";
  
  // 开始对话
  await startChat(userId, "三体", "叶文洁", "你好");
  
  // 继续对话（极简！）
  const response1 = await continueChat(userId, "你为什么发送信号？");
  console.log(response1.data.response);
  
  // 继续对话
  const response2 = await continueChat(userId, "你后悔吗？");
  console.log(response2.data.response);
  
  // 继续对话
  const response3 = await continueChat(userId, "如果重来你会怎么做？");
  console.log(response3.data.response);
}
```

### Python

```python
import requests

BASE_URL = "http://localhost:8000"

def start_chat(user_id, book_title, role_name, user_input):
    """开始对话"""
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
    return response.json()

def continue_chat(user_id, user_input):
    """继续对话 - 极简！"""
    response = requests.post(
        f"{BASE_URL}/api/roleplay/continue-conversation",
        json={
            "user_id": user_id,
            "user_input": user_input
            # ✅ 只需要2个字段！
        },
        timeout=60
    )
    return response.json()

# 使用示例
user_id = "user123"

# 开始对话
start_chat(user_id, "三体", "叶文洁", "你好")

# 继续对话（极简！）
response1 = continue_chat(user_id, "你为什么发送信号？")
print(response1["data"]["response"])

response2 = continue_chat(user_id, "你后悔吗？")
print(response2["data"]["response"])

response3 = continue_chat(user_id, "如果重来你会怎么做？")
print(response3["data"]["response"])
```

---

## 🎯 字段说明

### continue-conversation API

| 字段 | 必需？ | 说明 |
|------|--------|------|
| `user_id` | ✅ 必需 | 用户ID |
| `user_input` | ✅ 必需 | 用户输入的问题/对话内容 |
| `conversation_id` | ❌ 可选 | 会话ID（不传则自动使用该用户的最近对话） |
| `role_name` | ❌ 可选 | 角色名称（不传则自动从Redis读取） |
| `book_title` | ❌ 可选 | 书籍名称（不传则自动从Redis读取） |

**通常只需要传递前2个必需字段！**

---

## ❓ 常见问题

### Q1: 什么时候需要传 conversation_id？

**A**: 通常不需要。只在以下情况需要：
- 用户想切换到之前的某个对话
- 用户同时在进行多个角色对话，想切换角色
- 需要恢复1小时前的对话（Redis已过期）

### Q2: 如果我不传 conversation_id，会发生什么？

**A**: 后端会自动读取该 `user_id` 的最近一次活跃对话。如果找不到（比如是新用户），会提示：
```json
{
  "success": false,
  "detail": "未找到用户的活跃对话。请先调用 /chat-with-character 开始对话。"
}
```

### Q3: 一个用户可以同时与多个角色对话吗？

**A**: 当前实现是：每个用户只维护一个"活跃对话"。
- 如果开始新对话，会覆盖之前的活跃对话ID
- 但之前的对话数据仍在Redis中（1小时内有效）
- 如果需要切换回之前的对话，可以手动传递 `conversation_id`

### Q4: Redis中的数据什么时候过期？

**A**: 1小时后自动过期。过期后：
- 无法继续该对话（需要重新开始）
- 需要再次调用 `/chat-with-character` 开始新对话

### Q5: 在Swagger中测试时，还看到其他字段怎么办？

**A**: Swagger会显示所有字段（包括可选字段）。测试时：
1. 只填写 `user_id` 和 `user_input`
2. 其他字段留空或直接删除
3. 后端会自动处理

---

## 🆚 方案对比

### 方案A（原始）
```json
{
  "user_id": "123",
  "user_input": "你为什么发送信号",
  "conversation_id": "abc123...",  // ← 需要手动传递
  "role_name": "叶文洁",            // ← 需要手动传递
  "book_title": "三体"              // ← 需要手动传递
}
```
❌ 需要前端保存和传递5个字段

### 方案B（优化）
```json
{
  "user_id": "123",
  "user_input": "你为什么发送信号",
  "conversation_id": "abc123..."   // ← 需要手动传递
}
```
✅ role_name 和 book_title 自动从Redis读取  
❌ 仍需要传递 conversation_id

### 方案C（完全自动化 - 当前）
```json
{
  "user_id": "123",
  "user_input": "你为什么发送信号"
}
```
✅ conversation_id 自动读取用户的活跃对话  
✅ role_name 和 book_title 自动从Redis读取  
✅ **只需要2个字段！**

---

## 📊 完整API文档

查看完整的Swagger API文档：
```
http://localhost:8000/docs
```

在 Swagger UI 中测试时，只需填写 `user_id` 和 `user_input` 即可！

---

## ✨ 总结

**继续对话只需要2个字段**：
```json
{
  "user_id": "123",
  "user_input": "你为什么发送信号"
}
```

🎉 **极致简化！**

**创建时间**: 2025-12-20  
**方案**: 方案C - 完全自动化  
**状态**: ✅ 生产可用

