"""
跨时空对话服务
"""
from typing import Dict, Any, Optional
from src.core.coze_client import coze_client
from src.config.settings import settings
from src.config.redis import get_async_redis
import logging
import json

logger = logging.getLogger(__name__)


class RoleplayService:
    """跨时空对话服务类"""
    
    def _get_redis_key(self, conversation_id: str) -> str:
        """生成对话上下文的Redis键"""
        return f"roleplay:context:{conversation_id}"
    
    def _get_active_conversation_key(self, user_id: str) -> str:
        """生成用户活跃对话的Redis键"""
        return f"roleplay:active:{user_id}"
    
    async def _save_context_to_redis(
        self,
        conversation_id: str,
        role_name: str,
        book_title: str,
        user_id: str
    ):
        """保存对话上下文到Redis"""
        try:
            redis_client = await get_async_redis()
            context = {
                "role_name": role_name,
                "book_title": book_title,
                "user_id": user_id
            }
            key = self._get_redis_key(conversation_id)
            # 保存1小时
            await redis_client.setex(key, 3600, json.dumps(context))
            logger.info(f"Saved roleplay context to Redis: {conversation_id}")
            
            # 🔥 同时保存为该用户的活跃对话（方案升级：自动管理conversation_id）
            active_key = self._get_active_conversation_key(user_id)
            await redis_client.setex(active_key, 3600, conversation_id)
            logger.info(f"Saved active conversation for user {user_id}: {conversation_id}")
        except Exception as e:
            logger.error(f"Failed to save context to Redis: {str(e)}")
            # 不抛出异常，Redis失败不应该影响对话
    
    async def _get_context_from_redis(self, conversation_id: str) -> Optional[Dict[str, str]]:
        """从Redis读取对话上下文"""
        try:
            redis_client = await get_async_redis()
            key = self._get_redis_key(conversation_id)
            data = await redis_client.get(key)
            if data:
                context = json.loads(data)
                logger.info(f"Retrieved roleplay context from Redis: {conversation_id}")
                return context
            return None
        except Exception as e:
            logger.error(f"Failed to get context from Redis: {str(e)}")
            return None
    
    async def _get_active_conversation_id(self, user_id: str) -> Optional[str]:
        """获取用户的活跃对话ID"""
        try:
            redis_client = await get_async_redis()
            active_key = self._get_active_conversation_key(user_id)
            conversation_id = await redis_client.get(active_key)
            if conversation_id:
                logger.info(f"Retrieved active conversation for user {user_id}: {conversation_id}")
                return conversation_id
            return None
        except Exception as e:
            logger.error(f"Failed to get active conversation from Redis: {str(e)}")
            return None
    
    async def chat_with_character(
        self,
        user_id: str,
        book_title: str,
        role_name: str,
        user_input: str,
        conversation_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        与书中角色或作者对话
        
        Args:
            user_id: 用户ID
            book_title: 书籍名称
            role_name: 角色名称或作者名称
            user_input: 用户问题/对话内容
            conversation_id: 会话ID（用于多轮对话）
            
        Returns:
            对话响应（包含角色和书籍信息用于后续对话）
        """
        try:
            # 构造对话消息
            message = f"我想和《{book_title}》中的{role_name}对话。我想问：{user_input}"
            
            # 调用 Coze Bot
            result = await coze_client.chat(
                bot_id=settings.coze_bot_roleplay,
                user_id=user_id,
                message=message,
                conversation_id=conversation_id
            )
            
            response_text = result.get("message", "")
            new_conversation_id = result.get("conversation_id", "")
            
            # 🔥 保存角色信息到Redis（方案B的核心）
            await self._save_context_to_redis(
                conversation_id=new_conversation_id,
                role_name=role_name,
                book_title=book_title,
                user_id=user_id
            )
            
            # 检查是否进入了角色扮演模式
            is_roleplay_mode = self._check_roleplay_mode(response_text)
            
            return {
                "response": response_text,
                "conversation_id": new_conversation_id,
                "role_name": role_name,
                "book_title": book_title,
                "is_roleplay_mode": is_roleplay_mode
            }
            
        except Exception as e:
            logger.error(f"Chat with character failed: {str(e)}")
            raise
    
    async def continue_conversation(
        self,
        user_id: str,
        user_input: str,
        conversation_id: Optional[str] = None,
        role_name: Optional[str] = None,
        book_title: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        继续与角色对话（方案C：自动管理conversation_id）
        
        Args:
            user_id: 用户ID
            user_input: 用户问题/对话内容
            conversation_id: 会话ID（可选，如果不提供则自动使用该用户的最近对话）
            role_name: 角色名称（可选，如果不提供则从Redis读取）
            book_title: 书籍名称（可选，如果不提供则从Redis读取）
            
        Returns:
            对话响应
        """
        try:
            # 🔥 如果没有提供conversation_id，自动读取用户的活跃对话ID
            if not conversation_id:
                logger.info(f"No conversation_id provided, fetching active conversation for user: {user_id}")
                conversation_id = await self._get_active_conversation_id(user_id)
                if not conversation_id:
                    raise ValueError(f"未找到用户 {user_id} 的活跃对话。请先调用 /chat-with-character 开始对话。")
                logger.info(f"Using active conversation: {conversation_id}")
            
            # 🔥 如果前端没有提供有效的角色信息，自动从Redis读取（方案B的核心）
            # 过滤掉无效值：None, 空字符串, "string"（Swagger默认示例值）
            is_role_invalid = not role_name or role_name.strip() == "" or role_name.lower() == "string"
            is_book_invalid = not book_title or book_title.strip() == "" or book_title.lower() == "string"
            
            if is_role_invalid or is_book_invalid:
                logger.info(f"Role/Book info not provided or invalid, reading from Redis for conversation: {conversation_id}")
                context = await self._get_context_from_redis(conversation_id)
                
                if context:
                    # 如果前端传的是无效值，用Redis中的值替换
                    if is_role_invalid:
                        role_name = context.get("role_name")
                    if is_book_invalid:
                        book_title = context.get("book_title")
                    logger.info(f"Retrieved from Redis - Role: {role_name}, Book: {book_title}")
                else:
                    logger.warning(f"No context found in Redis for conversation: {conversation_id}")
                    # Redis中没有，且前端传的也是无效值，清空它们
                    if is_role_invalid:
                        role_name = None
                    if is_book_invalid:
                        book_title = None
            
            # 检查是否退出
            is_exit = self._check_exit_keywords(user_input)
            
            # 构造消息，包含角色和书籍信息以保持上下文
            if role_name and book_title and not is_exit:
                message = f"继续与《{book_title}》中的{role_name}对话：{user_input}"
                logger.info(f"Constructed message with context: Role={role_name}, Book={book_title}")
            else:
                message = user_input
                logger.info("Using plain user input without context")
            
            result = await coze_client.chat(
                bot_id=settings.coze_bot_roleplay,
                user_id=user_id,
                message=message,
                conversation_id=conversation_id
            )
            
            response_text = result.get("message", "")
            new_conversation_id = result.get("conversation_id", "")
            
            # 如果conversation_id变化了，更新Redis中的上下文
            if new_conversation_id != conversation_id and role_name and book_title:
                await self._save_context_to_redis(
                    conversation_id=new_conversation_id,
                    role_name=role_name,
                    book_title=book_title,
                    user_id=user_id
                )
            
            return {
                "response": response_text,
                "conversation_id": new_conversation_id,
                "is_exit": is_exit,
                "role_name": role_name,
                "book_title": book_title
            }
            
        except Exception as e:
            logger.error(f"Continue conversation failed: {str(e)}")
            raise
    
    def _check_roleplay_mode(self, response: str) -> bool:
        """检查是否进入角色扮演模式"""
        # 简单检测：如果响应不是询问信息，则认为进入了角色扮演
        exit_keywords = ["请告诉我", "需要知道", "哪本书", "什么角色"]
        return not any(keyword in response for keyword in exit_keywords)
    
    def _check_exit_keywords(self, user_input: str) -> bool:
        """检查是否包含退出关键词"""
        exit_keywords = ["退出", "结束", "变回助手", "停止对话", "结束对话"]
        return any(keyword in user_input for keyword in exit_keywords)


# 创建服务实例
roleplay_service = RoleplayService()

