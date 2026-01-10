---
title: Bookmaster 项目汇报PPT逐页内容稿（可直接照此做PPT）
author: junbaoyang
date: 2025-12-21
---

> 说明：本文件是**逐页PPT脚本**（每页包含：标题、页面要点、建议配图/图示、讲稿/备注）。  
> 其中的“图”用ASCII绘制，做PPT时可用 draw.io / Excalidraw / PPT形状复刻。

---

## 第1页：封面

- **标题**：Bookmaster：基于 Coze 智能体的书籍推荐与互动平台（后端）
- **副标题**：FastAPI + Celery + Redis + PostgreSQL + Coze Chat API（CN）
- **署名/信息**：姓名 / 日期 / 版本 v1.0.0

**讲稿备注**：
- 本次汇报聚焦“后端工程化落地 + 高并发/长任务处理 + Coze API封装 + 多玩法能力集成”。

---

## 第2页：项目目标与核心价值

- **目标**：把 Coze 已发布智能体能力落到可运行的后端，提供统一API给前端调用
- **价值1**：统一封装 Coze Chat API（兼容中国区返回格式、支持流式）
- **价值2**：长耗时任务（视频生成）异步化：API快速返回任务ID，Worker后台跑
- **价值3**：状态型玩法（AVG游戏/跨时空对话）支持上下文保持与恢复
- **价值4**：文档与脚本齐全：快速启动、测试脚本、故障排查手册

**建议配图**：价值四象限/四个图标

---

## 第3页：总体架构（高层）

**页面要点**：
- API Server：FastAPI，处理HTTP请求、即时响应、投递任务
- Worker：Celery Worker，消费队列、执行视频生成/耗时任务
- Redis：队列Broker + 状态缓存（游戏/roleplay上下文）
- PostgreSQL：持久化（VideoTask、GameSave、ChatHistory）
- Coze：统一走 Chat API（中国区 `/open_api/v2/chat`）

**架构图（ASCII）**：

```
         ┌──────────────┐
Client → │  FastAPI API  │ ───────────┐
         └──────┬───────┘            │
                │                    │(chat / workflow via CozeClient)
                │                    ▼
                │             ┌──────────────┐
                │             │   Coze CN API │
                │             └──────────────┘
                │
        (enqueue video tasks)
                │
                ▼
         ┌──────────────┐      store state      ┌──────────────┐
         │     Redis     │ <───────────────────> │  PostgreSQL   │
         │  (Broker/DB)  │      persist records  │ (Video/Game)  │
         └──────┬───────┘                        └──────────────┘
                │
          consume tasks
                ▼
         ┌──────────────┐
         │ Celery Worker │
         └──────────────┘
```

**讲稿备注**：
- 这套结构解决了“Coze调用慢/不稳定”与“长任务阻塞”的工程问题：即时请求尽量轻，重任务下沉Worker。

---

## 第4页：技术栈与工程结构

- **Web框架**：FastAPI（异步友好、自动OpenAPI文档）
- **异步任务**：Celery + Redis
- **数据库**：PostgreSQL + SQLAlchemy + Alembic
- **HTTP客户端**：httpx（支持超时、流式）
- **项目分层**：config / core / modules / models / schemas

**目录结构（来自README）**：

```
src/
  config/ (settings/database/redis)
  core/   (coze_client/celery_app)
  modules/(book/video/game/chat/tarot/roleplay)
  models/ (VideoTask/GameSave/ChatHistory)
  schemas/(Pydantic models)
app.py / worker.py / alembic/
```

---

## 第5页：关键能力一：Coze Client 统一封装

**页面要点**：
- 统一入口：`src/core/coze_client.py` 的 `CozeClient`
- 中国区差异：请求字段 `user`、返回 `messages[]` 里 `type="answer"` 才是最终回答
- 超时策略：将默认超时提高到 120s（避免 `ReadTimeout`）
- 支持流式：`chat_stream()` 解析 `data:` 行（SSE风格）

**建议配图**：请求/响应格式对照表

**讲稿备注**：
- 这样业务模块不需要关心Coze细节，只管调用 `coze_client.chat(...)`。

---

## 第6页：关键能力二：流式对话（SSE）

**页面要点**：
- 端点：`POST /api/chat/stream`
- 返回：`text/event-stream`
- 前端可以实时显示生成内容，改善“等待体验”

**时序图（ASCII）**：

```
Client ──POST /api/chat/stream──> FastAPI
Client <─data: {...chunk...}───── FastAPI <── stream ── Coze
Client <─data: {...chunk...}───── FastAPI
Client <─data: [DONE]──────────── FastAPI
```

---

## 第7页：关键能力三：视频生成异步化（队列）

**页面要点**：
- 端点：`POST /api/videos/generate` 立即返回 `task_id`
- Worker：后台调用 Coze，写入 `video_tasks` 表，状态流转 `PENDING→PROCESSING→COMPLETED/FAILED`
- 查询：`GET /api/videos/task/{task_id}`、`GET /api/videos/user/{user_id}`

**队列流程（ASCII）**：

```
API: /videos/generate
  1) insert VideoTask(PENDING)
  2) enqueue celery job(task_id)
Worker:
  3) set status=PROCESSING
  4) call Coze → get video_url
  5) set status=COMPLETED + result_url
```

---

## 第8页：关键能力四：AVG 文字冒险（Redis状态机）

**页面要点**：
- 开始：`POST /api/game/start`（生成开场白 + 初始化状态到Redis）
- 行动：`POST /api/game/action`（从Redis取状态→构造上下文消息→Coze→更新Redis）
- 状态：`GET /api/game/state/{user_id}`（用于刷新/断线重连）
- 保存：`POST /api/game/save/{user_id}`（落库到 `game_saves`）

**状态结构（示意）**：

```
Redis key: game:session:{user_id}
{
  hp, round, book_name,
  conversation_id,   // 保持与Coze对话一致
  history: [ {round, choice, response} ... ]
}
```

---

## 第9页：状态恢复问题与修复（真实踩坑）

**问题**：恢复游戏状态后“没有选项”，导致无法继续玩  
**根因**：`/api/game/state` 返回的数据缺少 `choices`、`game_over`
**修复**：在 `get_game_state()` 构造完整返回（包含 choices 与 game_over）

**对比表**：
- 修复前：只返回 Redis 原始 state（无 choices）
- 修复后：返回 `{..., choices: [...], game_over: bool}`

---

## 第10页：历史记录不完整问题与修复（方案1）

**问题**：`game/action` 有完整内容，但 `game/state` 的 `history.response` 只有前100字  
**原因**：历史记录存储时做了截断 `content[:100]`（节省Redis）  
**选择**：方案1——保存完整历史（更符合演示与用户体验）  
**改动**：`"response": content`（保存完整内容）

**讲稿备注**：
- 10回合、每回合~1-2KB，总量~10-20KB/局，对Redis可承受。

---

## 第11页：新增能力：人物关系图谱（role_relation_figure）

**页面要点**：
- 端点：`POST /api/books/relationship-graph`
- 输入：book_name、author（可选）、user_id（可选）
- 输出：`graph.nodes[]` + `graph.edges[]` 的 JSON，可直接给 ECharts/D3
- 关键点：Bot可能返回“JSON字符串/带文字的JSON”，服务端做了解析兜底

**图谱数据结构（ASCII）**：

```
graph = {
  nodes: [{id, name, type, ...}, ...],
  edges: [{source, target, relation, ...}, ...]
}
```

---

## 第12页：跨时空对话（Roleplay）—从“参数繁琐”到“全自动”

**演进（真实问答驱动）**：
- v0：继续对话只发 user_input → 上下文容易跑偏（出现“塔罗化”）
- 方案B：保存 role_name/book_title 到Redis，继续对话可不传这两个字段
- 方案B踩坑：Swagger默认值 `"string"` 被当作真实角色名 → 过滤无效值
- 方案C：进一步保存“用户活跃 conversation_id”，继续对话只需要 `user_id + user_input`

**最终接口（方案C）**：
- 开始：`POST /api/roleplay/chat-with-character`（保存上下文+活跃对话）
- 继续：`POST /api/roleplay/continue-conversation`（只需2字段）

---

## 第13页：Roleplay 方案C内部机制（Redis键设计）

**页面要点**：
- 上下文key：`roleplay:context:{conversation_id}` → {role_name, book_title, user_id}
- 活跃对话key：`roleplay:active:{user_id}` → conversation_id
- TTL：1小时（与游戏一致）

**键示意（ASCII）**：

```
roleplay:active:U123  -> C789
roleplay:context:C789 -> { role_name: "叶文洁", book_title:"三体", user_id:"U123" }
```

---

## 第14页：数据库设计（ERD简图）

**表**：
- `video_tasks`：视频任务状态机
- `game_saves`：游戏存档
- `chat_history`：对话历史（可选）

**ERD（ASCII）**：

```
video_tasks(id PK, user_id, book_name, author, status, result_url, error_msg, created_at, updated_at)
game_saves (id PK, user_id, book_name, hp, round, history(JSON), created_at, updated_at)
chat_history(id PK, user_id, conversation_id, role, content, created_at)
```

---

## 第15页：完整API地图（按模块）

**建议展示**：表格（端点 / 方法 / 说明 / 是否异步）

- Health：`GET /health`
- Book：`POST /api/books/search`、`GET /api/books/detail/{book_name}`、`POST /api/books/relationship-graph`
- Video：`POST /api/videos/generate`、`GET /api/videos/task/{task_id}`、`GET /api/videos/user/{user_id}`
- Game：`POST /api/game/start`、`POST /api/game/action`、`GET /api/game/state/{user_id}`、`POST /api/game/save/{user_id}`
- Chat：`POST /api/chat/message`、`POST /api/chat/stream`
- Tarot：`POST /api/tarot/divine`
- Roleplay：`POST /api/roleplay/chat-with-character`、`POST /api/roleplay/continue-conversation`、`POST /api/roleplay/exit-roleplay`

---

## 第16页：稳定性与故障排查（从问答中沉淀）

**典型故障**：
- 端口占用：`[Errno 48] Address already in use`  
  解决：`lsof -ti:8000 | xargs kill -9`；提供脚本 `快速杀死服务.sh`
- Coze鉴权失败：401 / 4101 token incorrect  
  解决：使用中国区 base_url；更新 token；统一走 chat
- 数据库迁移重复类型：`taskstatus already exists`  
  解决：alembic迁移里使用 `if_not_exists=True`
- 超时：`httpx.ReadTimeout`  
  解决：提高超时；长任务异步化

---

## 第17页：性能与并发策略（工程化要点）

- **HTTP层**：FastAPI异步、短请求优先、避免阻塞
- **Coze调用**：统一超时、统一解析、可观测日志
- **长任务**：Celery并发（`--concurrency`）、失败重试策略（可扩展）
- **缓存/状态**：Redis TTL 管理，避免状态无限增长
- **数据库**：异步SQLAlchemy连接池（可扩展参数）

---

## 第18页：演示流程（Demo脚本）

**建议按 6 分钟演示**：
1) 打开 `http://localhost:8000/docs`
2) Chat：`/api/chat/message` 输入“推荐一本科幻书”
3) SSE：`/api/chat/stream` 展示实时输出
4) Relationship Graph：生成《三体》人物关系图谱（展示 nodes/edges）
5) Game：start → action 两回合 → state（模拟刷新）→ 继续 action
6) Video：generate → 返回task_id → 查询 task 状态

---

## 第19页：迭代时间线（本次对话驱动的真实工程演进）

**里程碑**：
- M1：初版后端搭建（FastAPI/Celery/Redis/Postgres/Alembic）
- M2：Coze API 从 workflow/run 迁移到 CN chat（修401/404/4101）
- M3：游戏上下文修复（conversation_id 持久化到Redis）
- M4：新增人物关系图谱接口
- M5：新增跨时空对话模块；方案B→C；过滤Swagger `"string"`；全自动续聊
- M6：游戏恢复 choices 修复；历史记录改为全量保存（方案1）
- M7：端口占用排查脚本化（快速杀死服务）

---

## 第20页：后续规划（可选增强）

- **把 book/search 改成异步**：与视频一致，避免长等待
- **Roleplay多会话并存**：active_key 支持“会话列表/最近N个”
- **游戏更真实的数值解析**：从Bot输出中解析HP变化/选项结构
- **可观测性**：结构化日志、链路ID、任务指标（Prometheus）
- **安全治理**：Token不硬编码、权限与限流、敏感信息脱敏

---

## 附录A：可直接复制到PPT的“架构图原稿”

```
Client
  │
  ▼
FastAPI API  ──(chat/stream)──▶ Coze CN Chat API
  │
  ├─(enqueue long tasks)──▶ Redis Queue ──▶ Celery Worker ──▶ Coze ──▶ Postgres
  │
  ├─(game/roleplay state)─▶ Redis State (TTL)
  │
  └─(persist records)────▶ PostgreSQL
```


