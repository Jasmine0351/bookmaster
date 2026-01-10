# 🎭 跨时空对话 API 使用指南

## API 信息

**功能**: 与书籍中的角色或作者进行跨时空对话  
**对应 Coze 工作流**: `Chat_With_Character_book`  
**特点**: 支持多轮对话，保持角色扮演上下文

---

## API 端点

### 1. 开始对话

**端点**: `POST /api/roleplay/chat-with-character`

**功能**: 开始与指定角色或作者对话

**请求示例**:
```json
{
  "user_id": "user123",
  "book_title": "三体",
  "role_name": "叶文洁",
  "user_input": "你为什么要向三体文明发送信号？"
}
```

**响应示例**:
```json
{
  "success": true,
  "message": "对话成功",
  "data": {
    "response": "那是一个疯狂的年代...",
    "conversation_id": "abc123",
    "role_name": "叶文洁",
    "book_title": "三体",
    "is_roleplay_mode": true
  }
}
```

### 2. 继续对话

**端点**: `POST /api/roleplay/continue-conversation`

**功能**: 继续与角色的多轮对话

**请求示例**（方案B - 推荐）:
```json
{
  "user_id": "user123",
  "user_input": "你后悔过吗？",
  "conversation_id": "abc123"
}
```

**重要**: 🎉 **方案B已实现** - `role_name` 和 `book_title` 是**可选参数**，如果不提供，后端会自动从Redis读取首次对话时保存的角色信息！

**响应示例**:
```json
{
  "success": true,
  "message": "对话成功",
  "data": {
    "response": "后悔？也许有过...",
    "conversation_id": "abc123",
    "is_exit": false,
    "role_name": "叶文洁",
    "book_title": "三体"
  }
}
```

### 3. 退出对话

**端点**: `POST /api/roleplay/exit-roleplay`

**功能**: 明确退出角色扮演模式

**请求示例**:
```json
{
  "user_id": "user123",
  "conversation_id": "abc123"
}
```

---

## 使用场景

### 场景 1: 与书籍角色对话

```bash
# 与哈利波特对话
curl -X POST 'http://localhost:8000/api/roleplay/chat-with-character' \
  -H 'Content-Type: application/json' \
  -d '{
    "user_id": "user1",
    "book_title": "哈利波特",
    "role_name": "哈利波特",
    "user_input": "在霍格沃茨的生活怎么样？"
  }'
```

### 场景 2: 与作者对话

```bash
# 与刘慈欣对话
curl -X POST 'http://localhost:8000/api/roleplay/chat-with-character' \
  -H 'Content-Type: application/json' \
  -d '{
    "user_id": "user1",
    "book_title": "三体",
    "role_name": "刘慈欣",
    "user_input": "创作三体的灵感来自哪里？"
  }'
```

### 场景 3: 多轮对话流程（方案B - 推荐）

```python
import requests

BASE_URL = "http://localhost:8000"

# 第1轮：开始对话（前端提供角色信息）
response1 = requests.post(f"{BASE_URL}/api/roleplay/chat-with-character", json={
    "user_id": "user123",
    "book_title": "三体",
    "role_name": "叶文洁",
    "user_input": "你为什么要向三体文明发送信号？"
})

data1 = response1.json()
conversation_id = data1['data']['conversation_id']
# 🎉 后端已自动保存角色信息到Redis，前端无需保存！

print("叶文洁:", data1['data']['response'])

# 第2轮：继续对话（无需传递角色信息，后端自动读取）
response2 = requests.post(f"{BASE_URL}/api/roleplay/continue-conversation", json={
    "user_id": "user123",
    "user_input": "你后悔过吗？",
    "conversation_id": conversation_id
    # ✅ 无需 role_name 和 book_title，后端会自动从Redis读取！
})

data2 = response2.json()
print("叶文洁:", data2['data']['response'])

# 第3轮：继续对话（同样无需传递角色信息）
response3 = requests.post(f"{BASE_URL}/api/roleplay/continue-conversation", json={
    "user_id": "user123",
    "user_input": "如果重来一次，你会怎么选择？",
    "conversation_id": data2['data']['conversation_id']
    # ✅ 仍然无需传递角色信息
})

data3 = response3.json()
print("叶文洁:", data3['data']['response'])
```

---

## 前端集成示例

### React 示例

```javascript
import { useState } from 'react';

function RoleplayChat() {
  const [conversationId, setConversationId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [roleInfo, setRoleInfo] = useState({ role: '', book: '' });

  // 开始对话
  const startChat = async (bookTitle, roleName, userInput) => {
    const response = await fetch('http://localhost:8000/api/roleplay/chat-with-character', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        user_id: 'user123',
        book_title: bookTitle,
        role_name: roleName,
        user_input: userInput
      })
    });

    const data = await response.json();
    if (data.success) {
      setConversationId(data.data.conversation_id);
      setRoleInfo({ role: roleName, book: bookTitle });
      setMessages([
        { role: 'user', content: userInput },
        { role: 'character', content: data.data.response }
      ]);
    }
  };

  // 继续对话
  const continueChat = async (userInput) => {
    const response = await fetch('http://localhost:8000/api/roleplay/continue-conversation', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        user_id: 'user123',
        user_input: userInput,
        conversation_id: conversationId,
        role_name: roleInfo.role,  // 保持上下文
        book_title: roleInfo.book   // 保持上下文
      })
    });

    const data = await response.json();
    if (data.success) {
      setConversationId(data.data.conversation_id);
      setMessages([
        ...messages,
        { role: 'user', content: userInput },
        { role: 'character', content: data.data.response }
      ]);
    }
  };

  return (
    <div>
      {/* UI components */}
    </div>
  );
}
```

---

## 支持的角色类型

### 经典文学
- **红楼梦**: 贾宝玉、林黛玉、王熙凤等
- **三国演义**: 诸葛亮、曹操、刘备等
- **西游记**: 孙悟空、唐僧、猪八戒等

### 现代小说
- **三体**: 叶文洁、罗辑、程心等
- **哈利波特**: 哈利、赫敏、邓布利多等
- **活着**: 福贵等

### 作者
- **刘慈欣** (三体)
- **J.K.罗琳** (哈利波特)
- **曹雪芹** (红楼梦)
- **余华** (活着)

---

## 注意事项

### 1. 保持上下文连贯（方案B已优化）

**🎉 方案B（推荐）** - 无需手动传递角色信息：
```json
{
  "user_input": "你后悔过吗？",
  "conversation_id": "abc123"
  // ✅ 后端自动从Redis读取角色信息，无需手动传递
}
```

**⚠️ 如果Redis中找不到上下文**（例如超过1小时或手动清理），可以手动传递：
```json
{
  "user_input": "你后悔过吗？",
  "conversation_id": "abc123",
  "role_name": "叶文洁",    // 可选：手动传递
  "book_title": "三体"       // 可选：手动传递
}
```

### 2. 响应时间

- **首次对话**: 15-30 秒
- **继续对话**: 10-25 秒
- 建议设置客户端超时为 60 秒

### 3. 退出对话

**方式 1**: 使用专用端点
```bash
POST /api/roleplay/exit-roleplay
```

**方式 2**: 在 user_input 中包含退出关键词
```json
{
  "user_input": "退出"  // 或"结束对话"、"变回助手"
}
```

### 4. 错误处理

```javascript
try {
  const response = await fetch('/api/roleplay/chat-with-character', {
    method: 'POST',
    body: JSON.stringify(payload)
  });
  
  const data = await response.json();
  
  if (!data.success) {
    console.error('对话失败:', data.message);
    return;
  }
  
  // 检查是否成功进入角色扮演模式
  if (!data.data.is_roleplay_mode) {
    console.warn('可能未成功进入角色扮演模式');
  }
  
} catch (error) {
  console.error('API 调用失败:', error);
}
```

---

## API 响应字段说明

### chat-with-character 响应

| 字段 | 类型 | 说明 |
|------|------|------|
| `response` | string | 角色的回复内容 |
| `conversation_id` | string | 对话ID（用于后续对话） |
| `role_name` | string | 角色名称 |
| `book_title` | string | 书籍名称 |
| `is_roleplay_mode` | boolean | 是否成功进入角色扮演模式 |

### continue-conversation 响应

| 字段 | 类型 | 说明 |
|------|------|------|
| `response` | string | 角色的回复内容 |
| `conversation_id` | string | 新的对话ID |
| `is_exit` | boolean | 是否退出了角色扮演 |
| `role_name` | string | 角色名称（回显） |
| `book_title` | string | 书籍名称（回显） |

---

## 常见问题

### Q1: 为什么第二轮对话内容不连贯？

**A**: 请确保在 `continue-conversation` 请求中包含 `role_name` 和 `book_title` 参数。

### Q2: 如何知道是否成功进入角色扮演模式？

**A**: 检查首次对话响应中的 `is_roleplay_mode` 字段。如果为 `false`，可能需要重新开始对话。

### Q3: 对话可以持续多久？

**A**: 理论上可以无限轮对话，但建议：
- 单次会话不超过 10-15 轮
- 每隔几轮重复角色和书籍信息以保持上下文

### Q4: 支持同时与多个角色对话吗？

**A**: 支持。不同的 `conversation_id` 代表不同的对话会话，可以并行进行。

---

## 性能优化建议

### 1. 缓存角色信息

```javascript
// 在客户端缓存角色和书籍信息
const chatSession = {
  conversationId: 'abc123',
  role: '叶文洁',
  book: '三体',
  messageCount: 0
};

// 避免每次都传递
```

### 2. 批量请求

如果需要与多个角色对话，可以并行发起请求：

```python
import asyncio

async def chat_with_multiple_characters():
    characters = [
        ("三体", "叶文洁", "你的想法是什么？"),
        ("三体", "罗辑", "面壁计划如何？")
    ]
    
    tasks = [
        start_chat(book, role, question)
        for book, role, question in characters
    ]
    
    results = await asyncio.gather(*tasks)
    return results
```

---

## 完整示例代码

查看项目中的示例文件：
- `examples/roleplay_chat.py` - Python 示例
- `examples/roleplay_chat.js` - JavaScript 示例

---

**创建时间**: 2025-12-20  
**API 版本**: v1.0  
**状态**: ✅ 生产可用

**提示**: 在继续对话时，始终传递 `role_name` 和 `book_title` 以保持最佳的上下文连贯性！

