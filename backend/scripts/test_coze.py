"""
工具脚本：测试 Coze API 连接
"""
import asyncio
import sys
from src.core.coze_client import coze_client
from src.config.settings import settings


async def test_coze_connection():
    """测试 Coze API 连接"""
    print("🔍 测试 Coze API 连接...")
    print(f"API Base URL: {settings.coze_api_base_url}")
    print(f"API Token: {settings.coze_api_token[:10]}...{settings.coze_api_token[-5:]}")
    print()
    
    try:
        # 测试工作流调用（使用书籍搜索作为示例）
        print("📚 测试书籍搜索工作流...")
        result = await coze_client.run_workflow(
            workflow_id=settings.coze_workflow_book_search,
            parameters={
                "query": "三体",
                "user_id": "test_user"
            }
        )
        
        print("✅ 连接成功！")
        print("响应数据：")
        print(result)
        return True
        
    except Exception as e:
        print(f"❌ 连接失败: {str(e)}")
        return False


if __name__ == "__main__":
    success = asyncio.run(test_coze_connection())
    sys.exit(0 if success else 1)

