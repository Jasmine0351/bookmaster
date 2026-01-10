# BookMaster 项目结构说明

## 📂 完整目录结构

```
bookmaster/
│
├── 📁 src/                          # 源代码目录
│   ├── 📁 config/                   # 配置模块
│   │   ├── __init__.py
│   │   ├── settings.py              # 环境变量配置（读取 .env）
│   │   ├── database.py              # 数据库连接配置
│   │   └── redis.py                 # Redis 连接配置
│   │
│   ├── 📁 core/                     # 核心功能模块
│   │   ├── __init__.py
│   │   ├── coze_client.py           # Coze API 客户端（HTTP 请求封装）
│   │   └── celery_app.py            # Celery 应用配置
│   │
│   ├── 📁 models/                   # 数据库模型（ORM）
│   │   └── __init__.py              # SQLAlchemy 模型定义
│   │                                # - VideoTask（视频任务）
│   │                                # - GameSave（游戏存档）
│   │                                # - ChatHistory（聊天历史）
│   │
│   ├── 📁 schemas/                  # Pydantic 模型（请求/响应）
│   │   └── __init__.py              # 所有请求和响应的数据模式
│   │
│   └── 📁 modules/                  # 业务模块（按功能划分）
│       │
│       ├── 📁 book/                 # 书籍搜索模块
│       │   ├── __init__.py
│       │   ├── controller.py        # 路由处理器（API 端点）
│       │   └── service.py           # 业务逻辑
│       │
│       ├── 📁 video/                # 视频生成模块
│       │   ├── __init__.py
│       │   ├── controller.py        # 视频 API 端点
│       │   ├── service.py           # 视频服务逻辑
│       │   └── tasks.py             # ⭐ Celery 异步任务
│       │
│       ├── 📁 game/                 # AVG 游戏模块
│       │   ├── __init__.py
│       │   ├── controller.py        # 游戏 API 端点
│       │   └── engine.py            # ⭐ 游戏引擎（Redis 状态机）
│       │
│       ├── 📁 chat/                 # 聊天模块
│       │   ├── __init__.py
│       │   ├── controller.py        # 聊天 API 端点（支持流式）
│       │   └── service.py           # 聊天服务逻辑
│       │
│       └── 📁 tarot/                # 塔罗占卜模块
│           ├── __init__.py
│           ├── controller.py        # 塔罗 API 端点
│           └── service.py           # 塔罗服务逻辑
│
├── 📁 alembic/                      # 数据库迁移
│   ├── env.py                       # Alembic 环境配置
│   ├── script.py.mako               # 迁移脚本模板
│   └── versions/                    # 迁移版本
│       └── 001_create_initial_tables.py
│
├── 📁 scripts/                      # 工具脚本
│   ├── test_coze.py                 # 测试 Coze API 连接
│   ├── test_redis.py                # 测试 Redis 连接
│   ├── test_database.py             # 测试数据库连接
│   └── run_tests.sh                 # 运行所有测试
│
├── 📄 app.py                        # ⭐ FastAPI 主应用入口
├── 📄 worker.py                     # ⭐ Celery Worker 入口
│
├── 📄 requirements.txt              # Python 依赖列表
├── 📄 .env.example                  # 环境变量示例
├── 📄 .env                          # ⚙️ 环境变量配置（需创建）
│
├── 📄 alembic.ini                   # Alembic 配置文件
│
├── 🚀 start_server.sh               # 启动 API 服务器
├── 🚀 start_worker.sh               # 启动 Celery Worker
├── 🚀 init_db.sh                    # 初始化数据库
├── 🚀 dev.sh                        # ⭐ 一键启动开发环境
│
├── 📖 README.md                     # 完整项目文档
├── 📖 QUICKSTART.md                 # 快速开始指南
└── 📖 PROJECT_STRUCTURE.md          # 本文件
```

## 🔍 核心文件说明

### 1. 入口文件

#### `app.py` - FastAPI 主应用
- 创建 FastAPI 应用实例
- 注册所有路由（books, videos, game, chat, tarot）
- 配置 CORS
- 全局异常处理
- 启动 uvicorn 服务器

**启动命令**: `python app.py`

#### `worker.py` - Celery Worker
- 配置 Celery 应用
- 导入所有异步任务
- 处理队列中的耗时任务（如视频生成）

**启动命令**: `celery -A worker.celery_app worker --loglevel=info`

### 2. 配置文件

#### `.env` - 环境变量
包含所有敏感配置：
- 数据库连接字符串
- Redis URL
- Coze API Token 和工作流 ID
- Celery 配置

#### `src/config/settings.py` - 配置管理
- 使用 Pydantic 读取 .env
- 提供类型安全的配置访问
- 统一管理所有配置项

### 3. 核心模块

#### `src/core/coze_client.py` - Coze API 客户端
核心功能：
- `run_workflow()`: 调用 Coze 工作流
- `chat()`: 非流式对话
- `chat_stream()`: 流式对话（SSE）

使用示例：
```python
from src.core.coze_client import coze_client

result = await coze_client.run_workflow(
    workflow_id="xxx",
    parameters={"query": "三体"}
)
```

#### `src/core/celery_app.py` - Celery 配置
- 创建 Celery 应用实例
- 配置 Redis 作为 broker 和 backend
- 设置任务超时、并发等参数

### 4. 数据库相关

#### `src/models/__init__.py` - ORM 模型
定义了三个数据表：
1. **VideoTask**: 视频生成任务
   - 记录任务状态（PENDING, PROCESSING, COMPLETED, FAILED）
   - 存储结果 URL 或错误信息

2. **GameSave**: 游戏存档
   - 持久化游戏进度
   - 存储 HP、回合数、历史记录

3. **ChatHistory**: 聊天历史（可选）
   - 记录用户与 AI 的对话

#### `alembic/` - 数据库迁移
- 版本控制数据库结构变更
- 支持升级和回滚
- 自动生成迁移脚本

**常用命令**:
```bash
alembic upgrade head        # 升级到最新版本
alembic downgrade -1        # 回滚一个版本
alembic revision -m "xxx"   # 创建新迁移
```

### 5. 业务模块

每个模块包含：
- **controller.py**: FastAPI 路由处理器
- **service.py**: 业务逻辑实现
- **tasks.py** (可选): Celery 异步任务

#### 模块间关系：
```
Controller (接收请求)
    ↓
Service (业务逻辑)
    ↓
Coze Client (调用 AI) / Database (数据持久化) / Redis (缓存)
```

## 🔄 数据流示例

### 场景 1: 即时响应（书籍搜索）

```
用户请求
    ↓
POST /api/books/search
    ↓
book/controller.py → book/service.py
    ↓
coze_client.run_workflow()
    ↓
返回结果给用户（< 5秒）
```

### 场景 2: 异步任务（视频生成）

```
用户请求
    ↓
POST /api/videos/generate
    ↓
video/service.py
    ├─→ 创建数据库记录（VideoTask, status=PENDING）
    └─→ 推送任务到 Redis 队列
    ↓
立即返回 task_id 给用户
    ↓
【后台 Worker 处理】
    ↓
video/tasks.py (Celery Worker)
    ├─→ 更新状态为 PROCESSING
    ├─→ 调用 Coze 生成视频（30-60秒）
    └─→ 更新状态为 COMPLETED，保存 URL
    ↓
用户轮询 GET /api/videos/task/{task_id} 查看进度
```

### 场景 3: 有状态游戏（AVG）

```
用户开始游戏
    ↓
POST /api/game/start
    ↓
game/engine.py
    ├─→ 初始化状态 {hp: 100, round: 1}
    ├─→ 存入 Redis (TTL 1小时)
    └─→ 调用 Coze 获取开场白
    ↓
用户做出选择
    ↓
POST /api/game/action
    ↓
    ├─→ 从 Redis 读取当前状态
    ├─→ 调用 Coze 计算下一轮
    ├─→ 更新状态（HP、回合数）
    └─→ 写回 Redis
    ↓
游戏结束时保存到数据库（GameSave）
```

## 🚀 启动流程

### 开发环境（推荐）

1. **确保服务运行**:
   ```bash
   # Redis
   redis-cli ping
   
   # PostgreSQL
   pg_isready
   ```

2. **初始化数据库**:
   ```bash
   ./init_db.sh
   ```

3. **一键启动**:
   ```bash
   ./dev.sh
   ```

这会自动：
- 创建虚拟环境
- 安装依赖
- 启动 Celery Worker（后台）
- 启动 FastAPI 服务器（前台）

### 生产环境

**使用 Docker Compose**:
```bash
docker-compose up -d
```

这会启动：
- PostgreSQL 容器
- Redis 容器
- API 服务器容器
- Celery Worker 容器

## 📊 监控与调试

### 查看日志

```bash
# API 服务器日志
tail -f logs/access.log

# Worker 日志
tail -f logs/worker.log
```

### Redis 监控

```bash
# 查看队列长度
redis-cli LLEN celery

# 查看游戏会话
redis-cli KEYS "game:session:*"
```

### 数据库查询

```bash
# 进入数据库
psql -U bookmaster -d bookmaster

# 查看任务
SELECT id, book_name, status, created_at FROM video_tasks ORDER BY created_at DESC LIMIT 10;
```

## 🔧 开发建议

### 添加新功能

1. **创建新模块**: `src/modules/your_feature/`
2. **定义数据模型**: 在 `src/models/` 添加 ORM 模型
3. **创建 Pydantic 模式**: 在 `src/schemas/` 添加请求/响应模型
4. **实现业务逻辑**: 创建 `service.py`
5. **添加路由**: 创建 `controller.py`
6. **注册路由**: 在 `app.py` 中导入并注册

### 调试技巧

1. **使用 Swagger UI**: http://localhost:8000/docs
2. **启用 DEBUG 模式**: `.env` 中设置 `DEBUG=True`
3. **查看 SQL 日志**: SQLAlchemy 会打印所有 SQL
4. **使用测试脚本**: `scripts/test_*.py`

## 📦 部署检查清单

- [ ] 修改 `.env` 中的所有 `your_xxx_here` 配置
- [ ] 设置强密码（数据库、Redis）
- [ ] 禁用 DEBUG 模式（`DEBUG=False`）
- [ ] 配置反向代理（Nginx）
- [ ] 设置 HTTPS 证书
- [ ] 配置日志轮转
- [ ] 设置监控告警
- [ ] 备份数据库

## 🎓 学习路径

1. **了解 FastAPI**: 查看 `app.py` 和各个 `controller.py`
2. **理解异步任务**: 查看 `video/tasks.py` 和 `worker.py`
3. **学习 Redis 状态管理**: 查看 `game/engine.py`
4. **掌握流式响应**: 查看 `chat/controller.py` 中的 SSE 实现
5. **数据库操作**: 查看各个 `service.py` 中的 SQLAlchemy 用法

---

**祝开发顺利！** 如有问题，请参考完整的 [README.md](README.md)

