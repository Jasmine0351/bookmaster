# BookMaster 快速开始指南

## 🎯 第一次使用？跟随这个指南！

### 1️⃣ 安装基础环境

**macOS:**
```bash
# 安装 Homebrew（如果还没有）
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# 安装 PostgreSQL
brew install postgresql@14
brew services start postgresql@14

# 安装 Redis
brew install redis
brew services start redis

# 安装 Python 3.10+
brew install python@3.10
```

**Ubuntu/Debian:**
```bash
# 更新包管理器
sudo apt update

# 安装 PostgreSQL
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql

# 安装 Redis
sudo apt install redis-server
sudo systemctl start redis

# 安装 Python 3.10+
sudo apt install python3.10 python3.10-venv python3-pip
```

### 2️⃣ 克隆并配置项目

```bash
# 进入项目目录
cd bookmaster

# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 3️⃣ 配置数据库

```bash
# 进入 PostgreSQL
psql postgres

# 在 PostgreSQL 中执行以下命令：
CREATE DATABASE bookmaster;
CREATE USER bookmaster WITH PASSWORD 'bookmaster123';
GRANT ALL PRIVILEGES ON DATABASE bookmaster TO bookmaster;
\q
```

### 4️⃣ 配置环境变量

✅ **已完成！** 项目已包含配置好的 `.env` 文件，无需手动配置。

**已配置内容**：
- ✅ `COZE_API_TOKEN`: 已配置
- ✅ `COZE_BOT_ROLEPLAY`: 7574345581876133914
- ✅ 其他工作流 ID: 已使用相同 Bot ID

**如需修改**，编辑 `.env` 文件：
```bash
nano .env
```

### 5️⃣ 初始化数据库

```bash
# 给脚本添加执行权限
chmod +x init_db.sh

# 运行初始化
./init_db.sh
```

### 6️⃣ 测试连接

```bash
# 给测试脚本添加执行权限
chmod +x scripts/run_tests.sh

# 运行所有测试
./scripts/run_tests.sh
```

如果所有测试都通过，恭喜！你可以开始启动服务了。

### 7️⃣ 启动服务

**一键启动（推荐）：**

```bash
# 给启动脚本添加执行权限
chmod +x dev.sh

# 启动所有服务
./dev.sh
```

**或分别启动：**

```bash
# 终端 1 - 启动 API 服务器
chmod +x start_server.sh
./start_server.sh

# 终端 2 - 启动 Celery Worker
chmod +x start_worker.sh
./start_worker.sh
```

### 8️⃣ 验证服务

打开浏览器访问：

- API 文档: http://localhost:8000/docs
- 健康检查: http://localhost:8000/health

### 9️⃣ 测试 API

在 Swagger UI (http://localhost:8000/docs) 中尝试以下 API：

1. **搜索书籍**: `POST /api/books/search`
   ```json
   {
     "query": "三体",
     "user_id": "test_user"
   }
   ```

2. **生成视频**: `POST /api/videos/generate`
   ```json
   {
     "book_name": "三体",
     "author": "刘慈欣",
     "user_id": "test_user"
   }
   ```

## 🔧 常见问题

### Redis 连接失败
```bash
# 检查 Redis 是否运行
redis-cli ping

# 如果没有响应，启动 Redis
brew services start redis  # macOS
sudo systemctl start redis  # Linux
```

### PostgreSQL 连接失败
```bash
# 检查 PostgreSQL 是否运行
pg_isready

# 如果失败，启动 PostgreSQL
brew services start postgresql@14  # macOS
sudo systemctl start postgresql  # Linux
```

### Celery Worker 无法启动
```bash
# 确保 Redis 正在运行
redis-cli ping

# 检查 .env 文件中的 CELERY_BROKER_URL 配置
cat .env | grep CELERY
```

### 数据库迁移失败
```bash
# 删除现有迁移并重新初始化
rm -rf alembic/versions/*.py
alembic revision --autogenerate -m "initial"
alembic upgrade head
```

## 📚 下一步

- 阅读完整的 [README.md](README.md) 了解详细功能
- 查看 [API 文档](http://localhost:8000/docs) 了解所有接口
- 查看 `src/modules/` 目录了解各模块实现

## 🆘 需要帮助？

如有问题，请提交 Issue 或查看项目文档。

---

**祝你使用愉快！** 🎉

