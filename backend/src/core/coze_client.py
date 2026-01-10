"""
Coze API 客户端封装 - 修复超时版本
"""
import httpx
import json
from typing import Dict, Any, Optional, AsyncGenerator
from src.config.settings import settings
import logging

logger = logging.getLogger(__name__)


class CozeClient:
    """Coze API 客户端"""
    
    def __init__(self):
        self.base_url = settings.coze_api_base_url
        self.api_token = settings.coze_api_token
        self.headers = {
            "Authorization": f"Bearer {self.api_token}",
            "Content-Type": "application/json",
        }
        # === 关键修改 1: 将默认基础超时从 60.0 改为 300.0 (5分钟) ===
        self.timeout = 300.0
    
    async def run_workflow(
        self,
        workflow_id: str,
        parameters: Dict[str, Any],
        timeout: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        调用 Coze 工作流
        """
        url = f"{self.base_url}/workflow/run"
        payload = {
            "workflow_id": workflow_id,
            "parameters": parameters
        }
        
        try:
            # 这里会使用 self.timeout (300秒)
            async with httpx.AsyncClient(timeout=timeout or self.timeout) as client:
                response = await client.post(
                    url,
                    headers=self.headers,
                    json=payload
                )
                response.raise_for_status()
                
                result = response.json()
                
                # Coze 返回的 data 字段可能是 JSON 字符串，需要解析
                if result.get("data"):
                    if isinstance(result["data"], str):
                        try:
                            result["data"] = json.loads(result["data"])
                        except json.JSONDecodeError:
                            pass
                
                logger.info(f"Workflow {workflow_id} executed successfully")
                return result
                
        except httpx.HTTPStatusError as e:
            logger.error(f"Workflow {workflow_id} failed: {e.response.text}")
            raise
        except Exception as e:
            logger.error(f"Workflow {workflow_id} error: {str(e)}")
            raise
    
    async def chat_stream(
        self,
        bot_id: str,
        user_id: str,
        message: str,
        conversation_id: Optional[str] = None
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """
        流式对话接口
        """
        url = f"{self.base_url}/chat"
        payload = {
            "bot_id": bot_id,
            "user": user_id,
            "query": message,
            "stream": True,
        }
        
        if conversation_id and str(conversation_id).strip().lower() != "string":
            payload["conversation_id"] = conversation_id
        
        try:
            # === 关键修改 2: 统一使用 self.timeout (300秒) ===
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                async with client.stream(
                    "POST",
                    url,
                    headers=self.headers,
                    json=payload
                ) as response:
                    response.raise_for_status()
                    
                    async for line in response.aiter_lines():
                        if line.startswith("data:"):
                            data_str = line[5:].strip()
                            if data_str and data_str != "[DONE]":
                                try:
                                    data = json.loads(data_str)
                                    yield data
                                except json.JSONDecodeError:
                                    continue
                                    
        except Exception as e:
            logger.error(f"Chat stream error: {str(e)}")
            raise
    
    async def chat(
        self,
        bot_id: str,
        user_id: str,
        message: str,
        conversation_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        非流式对话接口
        """
        url = f"{self.base_url}/chat"
        payload = {
            "bot_id": bot_id,
            "user": user_id,
            "query": message,
            "stream": False
        }
        
        if conversation_id:
            payload["conversation_id"] = conversation_id
        
        try:
            # === 关键修改 3: 统一使用 self.timeout (300秒) ===
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    url,
                    headers=self.headers,
                    json=payload
                )
                response.raise_for_status()
                result = response.json()
                
                if result.get("code") == 0:
                    messages = result.get("messages", [])
                    reply = ""
                    for msg in messages:
                        if msg.get("role") == "assistant" and msg.get("type") == "answer":
                            reply = msg.get("content", "")
                            break
                    
                    return {
                        "message": reply,
                        "conversation_id": result.get("conversation_id", "")
                    }
                else:
                    logger.error(f"Coze API error: {result}")
                    raise Exception(f"Coze API 返回错误: {result.get('msg', 'Unknown error')}")
                
        except Exception as e:
            logger.error(f"Chat error: {str(e)}")
            raise

# 创建全局客户端实例
coze_client = CozeClient()