"""
AVG 游戏引擎服务
利用 Redis 实现无状态工作流的有状态化
"""
import json
from typing import Dict, Any, Optional
from src.config.redis import sync_redis_client, get_async_redis
from src.core.coze_client import coze_client
from src.config.settings import settings
from src.config.database import AsyncSessionLocal
from src.models import GameSave
import uuid
import logging

logger = logging.getLogger(__name__)


class GameEngine:
    """AVG 游戏引擎类"""
    
    def __init__(self):
        self.redis_ttl = 3600  # Redis 缓存1小时
    
    def _get_redis_key(self, user_id: str) -> str:
        """获取 Redis 键名"""
        return f"game:session:{user_id}"
    
    async def start_game(self, user_id: str, book_name: str) -> Dict[str, Any]:
        """
        开始新游戏
        
        Args:
            user_id: 用户ID
            book_name: 书籍名称
            
        Returns:
            游戏初始状态和开场白
        """
        try:
            # 🔥 使用更详细的开场消息
            start_message = f"开始《{book_name}》的文字冒险游戏。\n"
            start_message += "请创造一个引人入胜的开场情节，设定初始场景，"
            start_message += "并给出3个具体的行动选项（格式：A. xxx B. xxx C. xxx）"
            
            result = await coze_client.chat(
                bot_id=settings.coze_workflow_avg_game,
                user_id=user_id,
                message=start_message
            )
            
            content = result.get("message", "欢迎来到文字冒险世界！")
            conversation_id = result.get("conversation_id", "")
            
            # 🔥 从开场回复中解析选项
            parsed_data = self._parse_game_response(content)
            choices = parsed_data.get("choices", ["选项A", "选项B", "选项C"])
            
            # 初始化游戏状态（包含 conversation_id）
            initial_state = {
                "hp": 100,
                "round": 1,
                "history": [],
                "book_name": book_name,
                "conversation_id": conversation_id,  # 保存对话ID
                "last_choices": choices  # 🔥 保存最后的选项
            }
            
            # 存入 Redis
            redis = await get_async_redis()
            await redis.setex(
                self._get_redis_key(user_id),
                self.redis_ttl,
                json.dumps(initial_state, ensure_ascii=False)
            )
            
            logger.info(f"Game started for user {user_id}, book: {book_name}, conversation_id: {conversation_id}")
            
            return {
                "content": content,
                "hp": 100,
                "round": 1,
                "choices": choices,  # 🔥 返回解析出的真实选项
                "game_over": False,
                "conversation_id": conversation_id
            }
            
        except Exception as e:
            logger.error(f"Start game failed: {str(e)}")
            raise
    
    async def next_round(self, user_id: str, choice: str) -> Dict[str, Any]:
        """
        处理下一轮游戏
        
        Args:
            user_id: 用户ID
            choice: 玩家选择（字母A/B/C）
            
        Returns:
            下一轮游戏状态
        """
        try:
            # 从 Redis 获取当前状态
            redis = await get_async_redis()
            key = self._get_redis_key(user_id)
            raw_data = await redis.get(key)
            
            if not raw_data:
                raise ValueError("游戏会话已过期，请重新开始")
            
            state = json.loads(raw_data)
            
            # 获取上一轮的选项列表
            last_choices = state.get("last_choices", [])
            
            # 🔥 找到用户选择的完整内容
            choice_letter = choice.upper().strip()
            choice_full_text = ""
            
            # 从上一轮的选项中找到对应的完整文本
            for option in last_choices:
                if option.startswith(f"{choice_letter}."):
                    choice_full_text = option
                    break
            
            # 如果没找到，使用字母
            if not choice_full_text:
                choice_full_text = f"{choice_letter}（选项未找到）"
                logger.warning(f"Could not find full text for choice {choice_letter}")
            
            # 构造包含完整上下文的消息（包含历史）
            book_name = state.get("book_name", "")
            current_hp = state.get("hp", 100)
            current_round = state.get("round", 1)
            history = state.get("history", [])
            
            # 🔥 构造更详细的消息，包含完整的选择内容
            message = f"继续《{book_name}》的文字冒险游戏。\n"
            message += f"当前状态：第{current_round}回合，HP: {current_hp}\n"
            
            # 添加最近2轮的历史（避免消息过长）
            if history:
                message += "\n之前的故事回顾：\n"
                recent_history = history[-2:] if len(history) > 2 else history
                for h in recent_history:
                    message += f"- 第{h['round']}回合：{h.get('choice_text', h['choice'])}\n"
            
            message += f"\n本回合我的选择是：{choice_full_text}\n"
            message += "\n请根据我的选择，生动描述接下来发生的故事情节，给出HP变化（格式：HP±数字），以及3个新的具体行动选项（格式：A. xxx B. xxx C. xxx）。故事要和我的选择紧密相关！"
            
            result = await coze_client.chat(
                bot_id=settings.coze_workflow_avg_game,
                user_id=user_id,
                message=message,
                conversation_id=state.get("conversation_id")  # 保持对话上下文
            )
            
            content = result.get("message", "")
            
            # 🔥 从回复中解析HP变化和选项
            parsed_data = self._parse_game_response(content)
            
            # 计算新HP
            hp_change = parsed_data.get("hp_change", -5)  # 默认-5
            new_hp = state["hp"] + hp_change
            if new_hp > 100:
                new_hp = 100
            if new_hp < 0:
                new_hp = 0
            
            # 提取选项
            choices = parsed_data.get("choices", ["选项A", "选项B", "选项C"])
            
            state["hp"] = new_hp
            state["round"] += 1
            state["conversation_id"] = result.get("conversation_id", "")
            state["last_choices"] = choices  # 🔥 保存最后的选项到状态
            state["history"].append({
                "round": state["round"] - 1,
                "choice": choice_letter,  # 保存选择的字母
                "choice_text": choice_full_text,  # 🔥 保存选择的完整文本
                "response": content,  # 保存完整内容
                "hp_change": hp_change
            })
            
            # 检查游戏是否结束
            game_over = new_hp <= 0 or state["round"] > 10  # 最多10回合
            
            if game_over:
                # 游戏结束，保存到数据库并清除 Redis
                await self._save_game_to_db(user_id, state)
                await redis.delete(key)
                
                ending_message = "\n\n游戏结束！"
                if new_hp <= 0:
                    ending_message += " 你的HP归零了..."
                else:
                    ending_message += " 恭喜你完成了所有回合！"
                
                return {
                    "content": content + ending_message,
                    "hp": new_hp,
                    "round": state["round"],
                    "choices": [],
                    "game_over": True,
                    "ending": "感谢游玩！"
                }
            else:
                # 继续游戏，更新 Redis
                await redis.setex(
                    key,
                    self.redis_ttl,
                    json.dumps(state, ensure_ascii=False)
                )
                
                return {
                    "content": content,
                    "hp": new_hp,
                    "round": state["round"],
                    "choices": choices,  # 🔥 返回解析出的真实选项
                    "game_over": False
                }
                
        except ValueError as e:
            raise
        except Exception as e:
            logger.error(f"Next round failed: {str(e)}")
            raise
    
    async def get_game_state(self, user_id: str) -> Optional[Dict[str, Any]]:
        """
        获取当前游戏状态（完整版，包含选项）
        
        Args:
            user_id: 用户ID
            
        Returns:
            游戏状态或 None（包含 choices 字段，以便继续游戏）
        """
        redis = await get_async_redis()
        raw_data = await redis.get(self._get_redis_key(user_id))
        
        if not raw_data:
            return None
        
        state = json.loads(raw_data)
        
        # 🔧 修复：添加 choices 字段，以便前端可以继续游戏
        # 检查游戏是否已结束
        hp = state.get("hp", 0)
        round_num = state.get("round", 1)
        game_over = hp <= 0 or round_num > 10
        
        # 🔥 返回保存的真实选项
        last_choices = state.get("last_choices", ["选项A", "选项B", "选项C"])
        
        # 返回完整的游戏状态，包含 choices
        return {
            "hp": hp,
            "round": round_num,
            "book_name": state.get("book_name", ""),
            "conversation_id": state.get("conversation_id", ""),
            "history": state.get("history", []),
            "choices": [] if game_over else last_choices,  # 🔥 使用保存的真实选项
            "game_over": game_over
        }
    
    async def save_game(self, user_id: str) -> bool:
        """
        手动保存游戏到数据库
        
        Args:
            user_id: 用户ID
            
        Returns:
            是否保存成功
        """
        try:
            state = await self.get_game_state(user_id)
            if not state:
                return False
            
            await self._save_game_to_db(user_id, state)
            return True
            
        except Exception as e:
            logger.error(f"Save game failed: {str(e)}")
            return False
    
    def _parse_game_response(self, content: str) -> Dict[str, Any]:
        """
        从Coze回复中解析HP变化和选项
        
        Args:
            content: Coze的回复内容
            
        Returns:
            包含 hp_change 和 choices 的字典
        """
        import re
        
        result = {
            "hp_change": -5,  # 默认值
            "choices": ["选项A", "选项B", "选项C"]  # 默认选项
        }
        
        # 解析HP变化（支持多种格式）
        # 格式1: HP+10 或 HP-10
        hp_pattern1 = r'HP([+\-])(\d+)'
        # 格式2: +10HP 或 -10HP
        hp_pattern2 = r'([+\-])(\d+)\s*HP'
        # 格式3: HP变化：+10 或 HP：-10
        hp_pattern3 = r'HP[变化：\s]*([+\-])(\d+)'
        
        for pattern in [hp_pattern1, hp_pattern2, hp_pattern3]:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                sign = match.group(1)
                value = int(match.group(2))
                result["hp_change"] = value if sign == '+' else -value
                logger.info(f"Parsed HP change: {result['hp_change']}")
                break
        
        # 解析选项（支持多种格式）
        # 格式1: A. xxx (换行或下个选项前) 或 A. xxx  B. xxx  C. xxx
        choices_pattern1 = r'([ABC])[.．、:：]\s*([^\n]+?)(?=\s+[ABC][.．、:：]|\n|$)'
        # 格式2: 选项A：xxx 选项B：xxx 选项C：xxx
        choices_pattern2 = r'选项([ABC])[：:]\s*([^\n]+?)(?=选项[ABC]|\n|$)'
        # 格式3: <选项> A. xxx </选项> 或 其他标签格式
        choices_pattern3 = r'<选项>.*?([ABC])[.．、:：]\s*([^\n]+?).*?</选项>'
        
        for pattern in [choices_pattern1, choices_pattern2, choices_pattern3]:
            matches = re.findall(pattern, content, re.DOTALL | re.IGNORECASE)
            if matches and len(matches) >= 3:
                # matches 是元组列表: [('A', '选项内容'), ('B', '选项内容'), ...]
                # 构造完整的选项文本
                result["choices"] = [f"{letter}. {text.strip()}" for letter, text in matches[:3]]
                logger.info(f"Parsed choices: {result['choices']}")
                break
        
        return result
    
    async def _save_game_to_db(self, user_id: str, state: Dict[str, Any]):
        """保存游戏到数据库"""
        async with AsyncSessionLocal() as session:
            save = GameSave(
                id=str(uuid.uuid4()),
                user_id=user_id,
                book_name=state["book_name"],
                hp=state["hp"],
                round=state["round"],
                history=state["history"]
            )
            session.add(save)
            await session.commit()


# 创建引擎实例
game_engine = GameEngine()

