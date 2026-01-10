"""
书籍搜索服务
"""
from typing import Dict, Any
from src.core.coze_client import coze_client
from src.config.settings import settings
import logging

logger = logging.getLogger(__name__)


class BookService:
    """书籍服务类"""
    
    async def search_books(self, query: str, user_id: str = None) -> Dict[str, Any]:
        """
        搜索书籍并获取推荐
        
        Args:
            query: 搜索关键词
            user_id: 用户ID（可选，用于个性化推荐）
            
        Returns:
            包含书籍列表和推荐的字典
        """
        try:
            # 使用 Chat API 调用 Bot（Bot 内部会调用书籍搜索插件）
            result = await coze_client.chat(
                bot_id=settings.coze_workflow_book_search,  # 使用 Bot ID
                user_id=user_id or "anonymous",
                message=f"帮我搜索《{query}》这本书"
            )
            
            # Bot 返回的是处理后的数据: {"message": "...", "conversation_id": "..."}
            return {
                "recommendation": result.get("message", ""),
                "conversation_id": result.get("conversation_id", "")
            }
            
        except Exception as e:
            logger.error(f"Book search failed: {str(e)}")
            raise
    
    # 替换你原来的 get_book_detail 函数
    async def get_book_detail(self, book_name: str, user_id: str = None) -> Dict[str, Any]:
        """
        获取书籍详细信息（带防崩溃兜底）
        """
        import json
        
        # 1. 定义兜底的“假详情”
        # 万一 AI 挂了，显示这个，保证页面不白屏
        mock_detail = {
            "title": book_name,
            "author": "未知作者",
            "category": "未知分类",
            "status": "连载中",
            "description": "系统暂时无法获取该书籍的 AI 简介，但您依然可以查看关系图谱。",
            "score": 8.5
        }

        try:
            print(f"📚 正在请求书籍详情: {book_name}...")
            
            # 构建 Prompt
            query = f"请简要介绍书籍《{book_name}》，返回JSON格式。包含：title, author, category, status, description(200字以内), score(0-10分)。"
            
            # --- 2. 尝试调用 API (加上错误捕获) ---
            try:
                # 假设你也是用 coze_client
                result = await coze_client.chat(
                    bot_id=settings.coze_workflow_book_search, # 确保这里的 bot_id 是对的
                    user_id=user_id or "system",
                    message=query
                )
            except Exception as api_err:
                print(f"❌ 书籍详情 API 调用失败: {str(api_err)}")
                return mock_detail  # 失败了直接返回假数据，不要报 500！

            # --- 3. 解析逻辑 ---
            response_text = result.get("message", "")
            
            # 简单的 JSON 提取
            import re
            json_match = re.search(r'```json\s*(.*?)\s*```', response_text, re.DOTALL)
            
            if json_match:
                data = json.loads(json_match.group(1))
                return data
            else:
                try:
                    return json.loads(response_text)
                except:
                    print("⚠️ 详情解析失败，返回兜底数据")
                    mock_detail["description"] = response_text # 至少把文本展示出来
                    return mock_detail

        except Exception as e:
            print(f"❌ 获取详情发生严重错误: {str(e)}")
            return mock_detail
    
    async def get_relationship_graph(
        self, 
        book_name: str, 
        author: str = None,
        user_id: str = None
    ) -> Dict[str, Any]:
        import json
        import re
        
        # --- 1. 定义兜底数据 (Mock Data) ---
        # 如果 AI 挂了，前端会显示这个，证明前端没问题
        mock_data = {
            "nodes": [
                {"id": "1", "name": f"{book_name}-主角(测试)", "type": "主角", "symbolSize": 50},
                {"id": "2", "name": "配角A", "type": "配角", "symbolSize": 30},
                {"id": "3", "name": "反派B", "type": "反派", "symbolSize": 30}
            ],
            "edges": [
                {"source": "1", "target": "2", "relation": "测试关系1"},
                {"source": "1", "target": "3", "relation": "测试关系2"}
            ]
        }

        print(f"\n====== 🟢 开始请求书籍图谱: {book_name} ======")

        try:
            # 构建 Prompt
            query = f"请帮我生成《{book_name}》"
            if author:
                query += f"（{author}著）"
            query += "的人物关系图谱，必须返回标准JSON格式。包含两个数组：nodes(id, name, type) 和 edges(source, target, relation)。不要返回任何多余文字。"
            
            # --- 2. 尝试调用 API (带详细错误捕捉) ---
            try:
                # 打印一下看看是不是卡在这里
                print("👉 正在发送请求给 Coze...") 
                
                result = await coze_client.chat(
                    bot_id=settings.coze_workflow_book_search,
                    user_id=user_id or "system",
                    message=query
                )
                
                print("✅ Coze 响应成功！正在解析数据...")
                
            except Exception as api_err:
                # 🔥 重点：如果这里打印出来了，说明是 Coze 连不上或者报错了 🔥
                print(f"❌ Coze API 调用失败，原因: {str(api_err)}")
                print("⚠️ 正在切换到兜底数据，防止前端白屏...")
                return { "graph": mock_data, "note": f"API Error: {str(api_err)}" }

            # --- 3. 解析数据 ---
            response_text = result.get("message", "")
            # 打印前 200 个字符，看看 AI 到底回了什么鬼东西
            print(f"📄 AI 返回原始内容 (前200字): {response_text[:200]}") 

            # 尝试提取 JSON
            json_match = re.search(r'```json\s*(.*?)\s*```', response_text, re.DOTALL)
            if json_match:
                json_str = json_match.group(1)
                graph_data = json.loads(json_str)
                print("✅ 正则提取 JSON 成功")
            else:
                try:
                    graph_data = json.loads(response_text)
                    print("✅ 直接解析 JSON 成功")
                except json.JSONDecodeError:
                    print("❌ JSON 解析失败，AI 可能回了纯文本")
                    # 解析失败也返回兜底数据
                    return { "graph": mock_data, "note": "解析失败，使用测试数据" }

            return {
                "graph": graph_data,
                "conversation_id": result.get("conversation_id", "")
            }
            
        except Exception as e:
            # --- 4. 最后的防线 ---
            print(f"❌ 系统内部严重错误: {str(e)}")
            return { "graph": mock_data, "note": "系统错误，使用测试数据" }

# 创建服务实例
book_service = BookService()

