"""
FastAPI 主应用入口 - 修复版
"""
import logging
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

# 1. 导入原来的配置和模块
from src.config.settings import settings
from src.modules.book import book_router
from src.modules.video import video_router
from src.modules.game import game_router
# from src.modules.chat import chat_router  <-- 注释掉旧的，避免干扰
from src.modules.tarot import tarot_router
from src.modules.roleplay import router as roleplay_router

# 2. 导入我们修好的 robot
import robot 

# ==========================================
# 3. 初始化 App (只做一次！)
# ==========================================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="BookMaster API",
    description="基于 Coze 智能体的书籍推荐与互动平台",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# ==========================================
# 4. 配置 CORS (解决前端跨域问题)
# ==========================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 简单粗暴，允许所有来源，防止 404/Network Error
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==========================================
# 5. 【核心】插入你的新聊天接口
# ==========================================

# 定义数据模型
class ChatRequest(BaseModel):
    message: str
    role: str = "通用助手"

# 定义接口：这个接口现在直接挂在 app 上，绝对不会 404
@app.post("/api/chat/ask")
async def chat_endpoint(request: ChatRequest):
    logger.info(f"🚀 [新接口] 收到消息: {request.message} | 角色: {request.role}")
    
    try:
        # 直接调用 robot.py
        reply = robot.get_ai_response(request.message, request.role)
        return {"reply": reply, "status": "success"}
    except Exception as e:
        logger.error(f"❌ Robot 报错: {e}")
        return {"reply": f"后端报错: {str(e)}", "status": "error"}

# ==========================================
# 6. 注册原来的路由 (书籍、视频等)
# ==========================================
app.include_router(book_router)
app.include_router(video_router)
app.include_router(game_router)
app.include_router(tarot_router)
app.include_router(roleplay_router)
# app.include_router(chat_router) # 暂时屏蔽旧的聊天路由

# ==========================================
# 7. 系统事件与启动
# ==========================================
@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "bookmaster-api"}

@app.get("/")
async def root():
    return {"service": "BookMaster API", "status": "running"}

@app.on_event("startup")
async def startup_event():
    logger.info("BookMaster API 正在启动...")

if __name__ == "__main__":
    # 启动服务
    uvicorn.run(
        app,  # 直接运行这里的 app 对象
        host="0.0.0.0",
        port=8000
    )