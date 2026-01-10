"""
书籍搜索路由
backend/src/modules/book/controller.py
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
from src.schemas import SuccessResponse  # 确保这里引入了统一响应结构
from .service import book_service
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/books", tags=["书籍"])

# --- 请求模型定义 ---
class BookSearchRequest(BaseModel):
    """书籍搜索请求"""
    query: str = Field(..., description="搜索关键词")
    user_id: Optional[str] = Field(None, description="用户ID")

class RelationshipGraphRequest(BaseModel):
    """人物关系图谱请求"""
    book_name: str = Field(..., description="书籍名称")
    author: Optional[str] = Field(None, description="作者名称")
    user_id: Optional[str] = Field(None, description="用户ID")

# --- 接口定义 ---

@router.post("/search", response_model=SuccessResponse)
async def search_books(request: BookSearchRequest):
    """搜索书籍"""
    try:
        result = await book_service.search_books(
            query=request.query,
            user_id=request.user_id
        )
        return SuccessResponse(
            success=True,
            message="搜索成功",
            data=result
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"搜索失败: {str(e)}")


# ⭐ 修复后的详情接口：使用 SuccessResponse + 兜底数据 ⭐
@router.get("/detail/{book_name}", response_model=SuccessResponse)
async def get_book_detail(book_name: str):
    print(f"🔍 [Router] 收到请求: 获取《{book_name}》详情")
    
    # 1. 定义兜底数据（防止 AI 挂了前端白屏）
    safe_data = {
        "title": book_name,
        "author": "未知",
        "status": "连载中",
        "description": "系统连接异常，仅显示基础信息，请检查 AI 服务配置。",
        "score": 0.0,
        "cover": "",
        "category": "未知"
    }

    try:
        from src.modules.book.service import BookService 
        # 注意：这里直接用导入的 book_service 实例也可以，或者重新实例化
        # 如果上面 import .service import book_service 已经有了，直接用 book_service 即可
        # 这里为了保险，保持你原有的实例化逻辑
        service = BookService()
        
        # 获取真实数据
        data = await service.get_book_detail(book_name=book_name)
        
        print("✅ [Router] Service 调用成功")
        
        # ⭐ 关键：使用项目统一的 SuccessResponse 包装 ⭐
        return SuccessResponse(
            success=True,
            message="获取成功",
            data=data
        )

    except Exception as e:
        print(f"💥 [Router] 报错捕获: {str(e)}")
        print("⚠️ [Router] 返回安全兜底数据")
        
        # ⭐ 关键：报错了也返回 success=True，只是数据是兜底的
        # 这样前端就不会因为 HTTP 500 而白屏
        return SuccessResponse(
            success=True,
            message="服务降级显示",
            data=safe_data
        )


@router.post("/relationship-graph", response_model=SuccessResponse)
async def get_relationship_graph(request: RelationshipGraphRequest):
    """获取书籍人物关系图谱"""
    try:
        result = await book_service.get_relationship_graph(
            book_name=request.book_name,
            author=request.author,
            user_id=request.user_id
        )

        return SuccessResponse(
            success=True,
            message="人物关系图谱生成成功",
            data=result,
        )
    except Exception as e:
        logger.error(f"Generate relationship graph failed: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail=f"生成人物关系图谱失败: {str(e)}"
        )