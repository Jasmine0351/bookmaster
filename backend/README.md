# 📚 Bookmaster - 全能书籍推荐专家后端系统

> 基于 Coze Bot API 的智能书籍推荐平台，支持书籍搜索、视频生成、角色对话、AVG 游戏、塔罗占卜等多种功能

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Latest-green.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## ✨ 核心特性

- 🤖 **智能对话**: 基于 Coze Bot 的自然语言交互
- 📖 **书籍搜索**: 精准匹配优质书籍资源
- 🎬 **视频生成**: 异步生成书籍推荐视频（Celery 队列）
- 🎮 **AVG 游戏**: 书籍主题文字冒险游戏（Redis 状态机）
- 🔮 **塔罗占卜**: 情绪疗愈与书籍处方
- 💬 **角色对话**: 与书籍角色/作者跨时空聊天

## 🚀 快速开始

### 环境要求

- Python 3.9+
- PostgreSQL 12+
- Redis 6+
- Coze API Token

### 1. 安装依赖

```bash
cd /Users/junbaoyang/Documents/bookmaster
pip install -r requirements.txt
```

### 2. 配置环境变量

已配置好的 `.env` 文件包含：

```env
# Coze API 配置（已配置中国区）
COZE_API_TOKEN=pat_O6PzylKipOXn6b3GY7k1gwiaw6wXYHsMtc8LR1potmPcl1A5BZHcW8e1MdGrhcxI
COZE_API_BASE_URL=https://api.coze.cn/open_api/v2
COZE_BOT_ROLEPLAY=7574345581876133914

# 数据库配置
DATABASE_URL=postgresql://bookmaster:bookmaster123@localhost:5432/bookmaster
REDIS_URL=redis://localhost:6379/0

# API 配置
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=True
```

### 3. 初始化数据库

```bash
# 创建数据库（如果还没有）
psql -U postgres -c "CREATE DATABASE bookmaster;"
psql -U postgres -c "CREATE USER bookmaster WITH PASSWORD 'bookmaster123';"
psql -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE bookmaster TO bookmaster;"

# 运行迁移
alembic upgrade head
```

### 4. 启动服务

#### 方式一：一键启动（推荐）

```bash
./dev.sh
```

#### 方式二：分别启动

```bash
# 终端 1: API 服务器
python app.py

# 终端 2: Celery Worker（视频生成队列）
python -m celery -A worker.celery_app worker --loglevel=info --concurrency=4 --pool=solo
```

### 5. 验证服务

```bash
# 健康检查
curl http://localhost:8000/health

# API 文档
open http://localhost:8000/docs
```

## 📡 API 端点

### 🏥 健康检查
```bash
GET /health
```

### 💬 聊天功能 ✅ **推荐使用**
```bash
POST /api/chat/message
Content-Type: application/json

{
  "user_id": "user123",
  "message": "推荐一本科幻书",
  "conversation_id": "可选-保持上下文"
}
```

**响应示例**:
```json
{
  "success": true,
  "message": "发送成功",
  "data": {
    "message": "我为你推荐《三体》...",
    "conversation_id": "abc123"
  }
}
```

### 📚 书籍搜索
```bash
POST /api/books/search
Content-Type: application/json

{
  "query": "三体",
  "user_id": "user123"
}
```

**注意**: 此接口可能需要较长时间（60-120秒），建议使用聊天接口。

### 🎬 视频生成（异步）

#### 创建任务
```bash
POST /api/videos/generate
Content-Type: application/json

{
  "book_name": "三体",
  "author": "刘慈欣",
  "user_id": "user123"
}
```

**响应**:
```json
{
  "success": true,
  "message": "视频生成任务已创建",
  "data": {
    "task_id": "uuid-xxx",
    "status": "PENDING"
  }
}
```

#### 查询任务状态
```bash
GET /api/videos/{task_id}
```

### 🎮 AVG 游戏

#### 开始游戏
```bash
POST /api/games/start
Content-Type: application/json

{
  "user_id": "player1",
  "book_name": "三体"
}
```

#### 下一回合
```bash
POST /api/games/next
Content-Type: application/json

{
  "user_id": "player1",
  "choice": "选项A"
}
```

### 🔮 塔罗占卜
```bash
POST /api/tarot/draw
Content-Type: application/json

{
  "user_id": "user123",
  "question": "我的事业运势如何？"
}
```

## 🧪 功能测试

### 测试聊天（快速响应）
```bash
curl -X POST 'http://localhost:8000/api/chat/message' \
  -H 'Content-Type: application/json' \
  -d '{"user_id": "test", "message": "你能做什么？"}'
```

### 测试视频生成
```bash
# 1. 创建任务
TASK_ID=$(curl -s -X POST 'http://localhost:8000/api/videos/generate' \
  -H 'Content-Type: application/json' \
  -d '{"book_name": "活着", "author": "余华", "user_id": "test"}' \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['data']['task_id'])")

# 2. 查询状态
curl "http://localhost:8000/api/videos/$TASK_ID"
```

### 测试游戏
```bash
# 开始游戏
curl -X POST 'http://localhost:8000/api/games/start' \
  -H 'Content-Type: application/json' \
  -d '{"user_id": "player1", "book_name": "哈利波特"}'
```

## 🏗️ 项目架构

```
bookmaster/
├── src/
│   ├── config/              # 配置层
│   │   ├── settings.py      # 环境变量加载
│   │   ├── database.py      # PostgreSQL 配置
│   │   └── redis.py         # Redis 配置
│   │
│   ├── core/                # 核心层
│   │   ├── coze_client.py   # 🔥 Coze API 客户端
│   │   └── celery_app.py    # Celery 配置
│   │
│   ├── modules/             # 业务模块
│   │   ├── book/            # 书籍搜索
│   │   │   ├── controller.py
│   │   │   └── service.py
│   │   ├── video/           # 视频生成
│   │   │   ├── controller.py
│   │   │   ├── service.py
│   │   │   └── tasks.py     # Celery 任务
│   │   ├── game/            # AVG 游戏
│   │   │   ├── controller.py
│   │   │   └── engine.py
│   │   ├── chat/            # 聊天服务
│   │   │   ├── controller.py
│   │   │   └── service.py
│   │   └── tarot/           # 塔罗占卜
│   │       ├── controller.py
│   │       └── service.py
│   │
│   ├── models/              # 数据模型
│   │   └── __init__.py      # SQLAlchemy ORM
│   │
│   └── schemas/             # API 模式
│       └── __init__.py      # Pydantic 模型
│
├── alembic/                 # 数据库迁移
│   ├── env.py
│   └── versions/
│       └── 001_create_initial_tables.py
│
├── logs/                    # 日志目录
├── app.py                   # 🚀 FastAPI 主入口
├── worker.py                # 🔄 Celery Worker
├── .env                     # 环境配置
├── requirements.txt         # Python 依赖
└── README.md               # 本文件
```

## 🔧 核心技术

### 后端框架
- **FastAPI**: 现代异步 Web 框架
- **SQLAlchemy**: ORM + PostgreSQL
- **Alembic**: 数据库迁移管理

### 异步任务
- **Celery**: 分布式任务队列
- **Redis**: 消息代理 + 缓存

### AI 集成
- **Coze Chat API**: 智能对话能力
- **httpx**: 异步 HTTP 客户端

## 📊 数据库设计

### VideoTask（视频任务表）
```sql
- id: UUID (主键)
- user_id: VARCHAR (用户 ID)
- book_name: VARCHAR (书籍名称)
- author: VARCHAR (作者)
- status: ENUM (PENDING/PROCESSING/COMPLETED/FAILED)
- result_url: VARCHAR (结果 URL)
- error_msg: TEXT (错误信息)
- created_at: TIMESTAMP
- updated_at: TIMESTAMP
```

### GameSave（游戏存档表）
```sql
- id: UUID (主键)
- user_id: VARCHAR
- book_name: VARCHAR
- hp: INTEGER
- round: INTEGER
- history: JSON
- updated_at: TIMESTAMP
```

### ChatHistory（聊天历史表）
```sql
- id: UUID (主键)
- user_id: VARCHAR
- conversation_id: VARCHAR
- message: TEXT
- response: TEXT
- created_at: TIMESTAMP
```

## ⚠️ 已知问题

### 1. API 超时问题
**症状**: 书籍搜索、塔罗占卜接口响应超过 120 秒

**原因**: Coze Bot 需要调用外部插件（得到好书搜索等）

**解决方案**:
1. **推荐方式**: 使用聊天接口 `/api/chat/message`
   ```bash
   curl -X POST 'http://localhost:8000/api/chat/message' \
     -d '{"user_id": "test", "message": "搜索《三体》这本书"}'
   ```

2. **备选方案**: 将书籍搜索改为异步任务（参考视频生成）

### 2. Token 过期
**症状**: 返回 4101 错误 "Token incorrect"

**解决方案**:
1. 登录 [Coze 平台](https://www.coze.cn)
2. 进入工作空间 → 获取新 Token
3. 更新 `.env` 中的 `COZE_API_TOKEN`
4. 重启服务

## 🔍 监控与调试

### 查看日志
```bash
# API 日志
tail -f logs/api.log

# Worker 日志
tail -f logs/worker.log

# 实时监控
watch -n 2 'tail -n 20 logs/api.log'
```

### Redis 监控
```bash
redis-cli
> INFO
> KEYS *
> LLEN celery  # 查看队列长度
```

### 数据库查询
```bash
psql -U bookmaster -d bookmaster
\dt                           # 列出所有表
SELECT * FROM video_tasks;    # 查询视频任务
SELECT * FROM game_saves;     # 查询游戏存档
```

## 🚨 故障排查

### 服务无法启动
```bash
# 检查端口占用
lsof -i:8000
kill -9 <PID>

# 检查 PostgreSQL
pg_isready
sudo service postgresql start

# 检查 Redis
redis-cli ping
sudo service redis start
```

### Worker 无法处理任务
```bash
# 检查 Celery 进程
ps aux | grep celery

# 清空队列
redis-cli
> FLUSHDB

# 重启 Worker
pkill -f celery
python -m celery -A worker.celery_app worker --loglevel=info
```

## 📈 性能优化建议

### 1. 添加缓存
```python
# 在 book_service.py 中
cache_key = f"book:{query}"
if cached := await redis.get(cache_key):
    return json.loads(cached)
```

### 2. 连接池优化
```python
# config/database.py
engine = create_async_engine(
    settings.database_url,
    pool_size=20,          # 增加连接池
    max_overflow=10,
    pool_pre_ping=True
)
```

### 3. 异步改造
将长时间 API 调用改为异步任务：
```python
@celery_app.task
def async_book_search(query, user_id):
    # 异步处理书籍搜索
    pass
```

## 📝 开发指南

### 添加新的 API 端点

1. **创建 Service** (`src/modules/xxx/service.py`)
```python
class XxxService:
    async def do_something(self):
        return await coze_client.chat(...)
```

2. **创建 Controller** (`src/modules/xxx/controller.py`)
```python
@router.post("/xxx")
async def xxx_endpoint(request: XxxRequest):
    result = await xxx_service.do_something()
    return ResponseModel(success=True, data=result)
```

3. **注册路由** (`app.py`)
```python
from src.modules.xxx.controller import router as xxx_router
app.include_router(xxx_router, prefix="/api/xxx", tags=["XXX"])
```

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

### 开发流程
1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📄 许可证

MIT License - 详见 [LICENSE](LICENSE) 文件

## 🙏 致谢

- [FastAPI](https://fastapi.tiangolo.com/) - 现代 Python Web 框架
- [Coze](https://www.coze.cn) - AI Bot 平台
- [Celery](https://docs.celeryproject.org/) - 分布式任务队列

---

**当前版本**: v1.0.0  
**最后更新**: 2025-12-20  
**维护者**: @junbaoyang

如有问题，请查看 [项目启动指南.md](项目启动指南.md) 获取详细说明。
