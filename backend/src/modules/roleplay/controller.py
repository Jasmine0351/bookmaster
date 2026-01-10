"""
跨时空对话路由
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
from src.schemas import SuccessResponse
from .service import roleplay_service
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/roleplay", tags=["跨时空对话"])


class ChatWithCharacterRequest(BaseModel):
    """与角色对话请求"""
    user_id: str = Field(..., description="用户ID")
    book_title: str = Field(..., description="书籍名称")
    role_name: str = Field(..., description="角色名称或作者名称")
    user_input: str = Field(..., description="用户问题/对话内容")
    conversation_id: Optional[str] = Field(None, description="会话ID（多轮对话）")


class ContinueConversationRequest(BaseModel):
    """继续对话请求（方案C：完全自动化）"""
    user_id: str = Field(..., description="用户ID")
    user_input: str = Field(..., description="用户问题/对话内容")
    conversation_id: Optional[str] = Field(None, description="会话ID（可选，不传则自动使用该用户的最近对话）")
    role_name: Optional[str] = Field(None, description="角色名称（可选，不传则自动从Redis读取）")
    book_title: Optional[str] = Field(None, description="书籍名称（可选，不传则自动从Redis读取）")


@router.post("/chat-with-character")
async def chat_with_character(request: ChatWithCharacterRequest):
    """
    与书中角色或作者跨时空对话
    
    对应 Coze 工作流：Chat_With_Character_book
    
    可以与任何书籍中的角色或作者进行对话交流。
    
    Example Request:
        ```json
        {
          "user_id": "user123",
          "book_title": "三体",
          "role_name": "叶文洁",
          "user_input": "你为什么要向三体文明发送信号？"
        }
        ```
    
    Example Response:
        ```json
        {
          "success": true,
          "data": {
            "response": "（叶文洁的回答）...",
            "conversation_id": "xxx",
            "role_name": "叶文洁",
            "book_title": "三体",
            "is_roleplay_mode": true
          }
        }
        ```
    
    支持的对话对象：
        - 书籍角色：如"哈利波特"、"叶文洁"、"贾宝玉"等
        - 书籍作者：如"刘慈欣"、"J.K.罗琳"、"曹雪芹"等
    
    多轮对话：
        - 返回的 conversation_id 可用于继续对话
        - 传入相同的 conversation_id 即可保持对话上下文
    
    退出对话：
        - 发送"退出"、"结束对话"等关键词
        - 或调用 /continue-conversation 并在 user_input 中包含退出关键词
    """
    try:
        result = await roleplay_service.chat_with_character(
            user_id=request.user_id,
            book_title=request.book_title,
            role_name=request.role_name,
            user_input=request.user_input,
            conversation_id=request.conversation_id
        )
        
        return SuccessResponse(
            success=True,
            message="对话成功",
            data=result
        )
        
    except Exception as e:
        logger.error(f"Chat with character failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"对话失败: {str(e)}"
        )


@router.post("/continue-conversation")
async def continue_conversation(request: ContinueConversationRequest):
    """
    继续与角色对话（方案C：完全自动化）
    
    🎉 **最简单的用法** - 只需要2个必需字段：
    
    Example Request（推荐）:
        ```json
        {
          "user_id": "user123",
          "user_input": "你后悔过吗？"
        }
        ```
    
    ⚠️ **可选字段说明**（通常不需要传递）：
        - `conversation_id`: 可选，如果不提供，后端会自动使用该用户的最近一次对话
        - `role_name`: 可选，如果不提供，后端会自动从Redis读取首次对话时保存的角色信息
        - `book_title`: 可选，如果不提供，后端会自动从Redis读取首次对话时保存的书籍信息
    
    🔄 **工作原理**：
        1. 首次调用 `/chat-with-character` 时，后端自动保存：
           • 角色信息（role_name, book_title）到Redis
           • 该用户的活跃对话ID（conversation_id）
        
        2. 后续调用本接口时，只需传递 `user_id` 和 `user_input`：
           • conversation_id 自动读取该用户的最近对话
           • role_name 和 book_title 自动从Redis读取
        
        3. 如果需要切换到其他对话或角色，可以手动传递 `conversation_id`
    
    退出对话：
        在 user_input 中发送：
        - "退出"
        - "结束对话"
        - "变回助手"
        - "停止对话"
    """
    try:
        result = await roleplay_service.continue_conversation(
            user_id=request.user_id,
            user_input=request.user_input,
            conversation_id=request.conversation_id,
            role_name=request.role_name,  # 传递角色信息
            book_title=request.book_title  # 传递书籍信息
        )
        
        return SuccessResponse(
            success=True,
            message="对话成功",
            data=result
        )
        
    except Exception as e:
        logger.error(f"Continue conversation failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"继续对话失败: {str(e)}"
        )


@router.post("/exit-roleplay")
async def exit_roleplay(request: ContinueConversationRequest):
    """
    退出角色扮演模式
    
    明确退出当前的角色对话，返回正常的助手模式。
    """
    try:
        # 发送退出指令
        result = await roleplay_service.continue_conversation(
            user_id=request.user_id,
            user_input="退出角色扮演，变回书籍推荐助手",
            conversation_id=request.conversation_id
        )
        
        return SuccessResponse(
            success=True,
            message="已退出角色扮演模式",
            data=result
        )
        
    except Exception as e:
        logger.error(f"Exit roleplay failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"退出失败: {str(e)}"
        )

