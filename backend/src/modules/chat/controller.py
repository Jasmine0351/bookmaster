"""
聊天路由（角色扮演）
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from src.schemas import ChatRequest, SuccessResponse
from .service import chat_service
import json

router = APIRouter(prefix="/api/chat", tags=["聊天"])


@router.post("/message", response_model=SuccessResponse)
async def send_message(request: ChatRequest):
    """
    发送聊天消息（非流式）
    
    - **user_id**: 用户ID
    - **message**: 用户消息
    - **conversation_id**: 会话ID（可选，不传则创建新会话）
    """
    try:
        result = await chat_service.chat(
            user_id=request.user_id,
            message=request.message,
            conversation_id=request.conversation_id
        )
        
        return SuccessResponse(
            success=True,
            message="发送成功",
            data=result
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"发送消息失败: {str(e)}")


@router.post("/stream")
async def stream_message(request: ChatRequest):
    """
    发送聊天消息（流式）
    
    - **user_id**: 用户ID
    - **message**: 用户消息
    - **conversation_id**: 会话ID（可选）
    
    返回 Server-Sent Events (SSE) 流
    """
    async def event_generator():
        try:
            async for chunk in chat_service.chat_stream(
                user_id=request.user_id,
                message=request.message,
                conversation_id=request.conversation_id
            ):
                # 转换为 SSE 格式
                yield f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n"
            
            # 发送结束标记
            yield "data: [DONE]\n\n"
            
        except Exception as e:
            error_data = {"error": str(e)}
            yield f"data: {json.dumps(error_data, ensure_ascii=False)}\n\n"
    
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        }
    )

