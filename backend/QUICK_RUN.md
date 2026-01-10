# 一键启动脚本 - 快速版本

本项目已配置完成，按照以下步骤即可运行：

## 前置要求

确保已安装并启动以下服务：

### 1. 安装 Python 3.9+
```bash
python3 --version
```

### 2. 安装并启动 PostgreSQL
```bash
# macOS
brew install postgresql@14
brew services start postgresql@14

# Ubuntu/Debian
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql

# 验证
pg_isready
```

### 3. 安装并启动 Redis
```bash
# macOS
brew install redis
brew services start redis

# Ubuntu/Debian
sudo apt install redis-server
sudo systemctl start redis

# 验证
redis-cli ping
# 应该返回: PONG
```

## 快速启动（3 步）

### 步骤 1: 创建数据库

```bash
# 创建数据库和用户
psql postgres -c "CREATE DATABASE bookmaster;"
psql postgres -c "CREATE USER bookmaster WITH PASSWORD 'bookmaster123';"
psql postgres -c "GRANT ALL PRIVILEGES ON DATABASE bookmaster TO bookmaster;"
```

### 步骤 2: 初始化项目

```bash
# 进入项目目录
cd /Users/junbaoyang/Documents/bookmaster

# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 初始化数据库表
alembic upgrade head
```

### 步骤 3: 启动服务

```bash
# 给启动脚本添加执行权限
chmod +x dev.sh start_server.sh start_worker.sh

# 一键启动（推荐）
./dev.sh
```

**或者分别启动：**

```bash
# 终端 1 - 启动 API 服务器
./start_server.sh

# 终端 2 - 启动 Worker
./start_worker.sh
```

## 访问项目

启动成功后，打开浏览器访问：

- **API 文档**: http://localhost:8000/docs
- **健康检查**: http://localhost:8000/health

## 测试 API

在 Swagger UI (http://localhost:8000/docs) 中测试：

### 1. 测试聊天功能
```
POST /api/chat/message
{
  "user_id": "test_user",
  "message": "你好"
}
```

### 2. 测试书籍搜索
```
POST /api/books/search
{
  "query": "三体",
  "user_id": "test_user"
}
```

## 常见问题

### Redis 连接失败
```bash
# 检查 Redis
redis-cli ping

# 如果失败，启动 Redis
brew services start redis  # macOS
sudo systemctl start redis  # Linux
```

### PostgreSQL 连接失败
```bash
# 检查 PostgreSQL
pg_isready

# 如果失败，启动 PostgreSQL
brew services start postgresql@14  # macOS
sudo systemctl start postgresql  # Linux
```

### Celery Worker 启动失败
```bash
# 确保在虚拟环境中
source venv/bin/activate

# 手动启动
celery -A worker.celery_app worker --loglevel=info --concurrency=4 --pool=solo
```

## 配置说明

项目已配置好以下内容：

- ✅ **Coze API Token**: 已配置
- ✅ **Bot ID**: 7574345581876133914
- ✅ **数据库**: bookmaster/bookmaster123@localhost:5432
- ✅ **Redis**: localhost:6379

如需修改，编辑 `.env` 文件。

## 停止服务

按 `Ctrl+C` 停止服务。

如果使用后台运行：
```bash
# 查找进程
ps aux | grep python
ps aux | grep celery

# 杀死进程
kill <PID>
```

---

**祝您使用愉快！** 🚀

如有问题，请查看完整文档：[README.md](README.md)

