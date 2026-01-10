# 🚀 快速启动指南

## ✅ 已配置完成

项目已完全配置好，可以直接运行！

**已配置内容**：
- ✅ Coze API Token
- ✅ Bot ID: 7574345581876133914
- ✅ 数据库配置
- ✅ Redis 配置

---

## 🎯 一键启动（3 步）

### 第 1 步：确保服务运行

```bash
# 检查 Redis
redis-cli ping
# 应返回: PONG

# 检查 PostgreSQL
pg_isready
# 应返回: 数据库已就绪
```

**如果未运行，请启动**：

```bash
# macOS
brew services start redis
brew services start postgresql@14

# Linux
sudo systemctl start redis
sudo systemctl start postgresql
```

### 第 2 步：初始化项目（首次运行）

```bash
cd /Users/junbaoyang/Documents/bookmaster

# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 创建数据库
psql postgres -c "CREATE DATABASE bookmaster;"
psql postgres -c "CREATE USER bookmaster WITH PASSWORD 'bookmaster123';"
psql postgres -c "GRANT ALL PRIVILEGES ON DATABASE bookmaster TO bookmaster;"

# 初始化数据库表
alembic upgrade head
```

### 第 3 步：启动服务

```bash
# 给脚本添加执行权限
chmod +x start.sh

# 一键启动
./start.sh
```

---

## 🎉 启动成功！

访问以下地址：

- **API 文档**: http://localhost:8000/docs
- **健康检查**: http://localhost:8000/health

---

## 🧪 测试 API

在 Swagger UI (http://localhost:8000/docs) 中测试：

### 1. 测试聊天（推荐先测试这个）

```json
POST /api/chat/message
{
  "user_id": "test_user",
  "message": "你好"
}
```

### 2. 测试书籍搜索

```json
POST /api/books/search
{
  "query": "三体",
  "user_id": "test_user"
}
```

### 3. 测试塔罗占卜

```json
POST /api/tarot/divine
{
  "question": "今天运气如何？",
  "user_id": "test_user"
}
```

---

## ❓ 常见问题

### Q: Redis 连接失败？
```bash
# 启动 Redis
brew services start redis  # macOS
sudo systemctl start redis  # Linux

# 测试连接
redis-cli ping
```

### Q: PostgreSQL 连接失败？
```bash
# 启动 PostgreSQL
brew services start postgresql@14  # macOS
sudo systemctl start postgresql  # Linux

# 测试连接
pg_isready
```

### Q: 数据库已存在错误？
```bash
# 忽略即可，这是正常的
# 或者删除重建：
psql postgres -c "DROP DATABASE IF EXISTS bookmaster;"
psql postgres -c "CREATE DATABASE bookmaster;"
```

### Q: 端口被占用？
```bash
# 查找占用 8000 端口的进程
lsof -i :8000

# 杀死进程
kill -9 <PID>
```

### Q: 虚拟环境未激活？
```bash
source venv/bin/activate
```

---

## 🛑 停止服务

按 `Ctrl+C` 即可停止所有服务。

---

## 📝 配置说明

项目使用的配置（`.env` 文件）：

```env
COZE_API_TOKEN=pat_rEGcxAbseErwuacIzZdXJioCKKeRV9AS4jy6HiXyakLmXFTHTDWUmbtWc8iNTeyu
COZE_BOT_ROLEPLAY=7574345581876133914
DATABASE_URL=postgresql://bookmaster:bookmaster123@localhost:5432/bookmaster
REDIS_URL=redis://localhost:6379/0
```

**注意**：目前所有功能都使用同一个 Bot ID。建议在 Coze 平台为不同功能创建专门的工作流。

---

## 🎓 下一步

- 查看 [README.md](README.md) 了解完整功能
- 查看 [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) 了解项目结构
- 在 Coze 平台创建更多专业的工作流

---

**祝您使用愉快！** 🎉

