"""
聊天服务（角色扮演）
"""
from typing import Dict, Any, AsyncGenerator
from src.core.coze_client import coze_client
from src.config.settings import settings
import logging

logger = logging.getLogger(__name__)


class ChatService:
    """聊天服务类"""
    
    async def chat_stream(
        self,
        user_id: str,
        message: str,
        conversation_id: str = None
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """
        流式聊天接口
        
        Args:
            user_id: 用户ID
            message: 用户消息
            conversation_id: 会话ID
            
        Yields:
            流式响应数据
        """
        # 过滤 Swagger 默认示例值 "string"
        if conversation_id and str(conversation_id).strip().lower() == "string":
            conversation_id = None

        try:
            yielded_any = False
            async for chunk in coze_client.chat_stream(
                bot_id=settings.coze_bot_roleplay,
                user_id=user_id,
                message=message,
                conversation_id=conversation_id,
            ):
                yielded_any = True
                yield chunk

            # 兜底：如果上游没有产生任何 chunk（但请求正常结束），降级走非流式拿到完整回答
            if not yielded_any:
                logger.warning("Coze stream returned no chunks; falling back to non-stream chat.")
                result = await coze_client.chat(
                    bot_id=settings.coze_bot_roleplay,
                    user_id=user_id,
                    message=message,
                    conversation_id=conversation_id,
                )
                # 以统一结构产出一条 chunk，前端至少能收到内容
                yield {
                    "message": result.get("message", ""),
                    "conversation_id": result.get("conversation_id", ""),
                    "fallback": True,
                }

        except Exception as e:
            logger.error(f"Chat stream failed: {str(e)}")
            raise
    
    async def chat(
        self,
        user_id: str,
        message: str,
        conversation_id: str = None
    ) -> Dict[str, Any]:
        """
        非流式聊天接口
        
        Args:
            user_id: 用户ID
            message: 用户消息
            conversation_id: 会话ID
            
        Returns:
            完整的聊天响应
        """
        try:
            # coze_client.chat() 已经返回处理过的数据: {"message": "...", "conversation_id": "..."}
            result = await coze_client.chat(
                bot_id=settings.coze_bot_roleplay,
                user_id=user_id,
                message=message,
                conversation_id=conversation_id
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Chat failed: {str(e)}")
            raise


# 创建服务实例
chat_service = ChatService()

