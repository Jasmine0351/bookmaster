"""
塔罗占卜服务
"""
from typing import Dict, Any
from src.core.coze_client import coze_client
from src.config.settings import settings
import logging

logger = logging.getLogger(__name__)


class TarotService:
    """塔罗占卜服务类"""
    
    async def divine(self, question: str, user_id: str = None) -> Dict[str, Any]:
        """
        塔罗占卜
        
        Args:
            question: 占卜问题
            user_id: 用户ID
            
        Returns:
            塔罗占卜结果
        """
        try:
            # 使用 Chat API 调用 Bot 进行塔罗占卜
            result = await coze_client.chat(
                bot_id=settings.coze_workflow_tarot,  # 使用 Bot ID
                user_id=user_id or "anonymous",
                message=f"我想问：{question}"
            )
            
            # Bot 返回的是处理后的数据
            message = result.get("message", "")
            
            # 解析消息，提取卡牌信息（假设Bot返回格式如：卡牌：愚者、正位；解读：...）
            cards = []
            interpretation = message
            advice = ""
            
            # 简单解析逻辑（可根据Bot实际输出调整）
            lines = message.split('\n')
            for line in lines:
                if line.startswith('卡牌：') or line.startswith('牌面：'):
                    card_part = line.split('：', 1)[1] if '：' in line else line
                    # 提取卡牌名称，如 "愚者、正位" -> "愚者"
                    card_names = [c.strip().split('、')[0] for c in card_part.split('；') if c.strip()]
                    cards.extend(card_names)
                elif line.startswith('解读：') or line.startswith('牌面解读：'):
                    interpretation = line.split('：', 1)[1] if '：' in line else line
                elif line.startswith('建议：') or line.startswith('导师建议：'):
                    advice = line.split('：', 1)[1] if '：' in line else line
            
            # 如果没有解析到卡牌，提供默认卡牌
            if not cards:
                cards = ['神秘卡牌']
            
            return {
                "cards": cards,
                "interpretation": interpretation,
                "advice": advice,
                "conversation_id": result.get("conversation_id", "")
            }
            
        except Exception as e:
            logger.error(f"Tarot divine failed: {str(e)}")
            raise


# 创建服务实例
tarot_service = TarotService()

