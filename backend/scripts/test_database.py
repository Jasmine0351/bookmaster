"""
工具脚本：测试数据库连接
"""
import asyncio
import sys
from sqlalchemy import text
from src.config.database import AsyncSessionLocal


async def test_database_connection():
    """测试数据库连接"""
    print("🔍 测试数据库连接...")
    
    try:
        async with AsyncSessionLocal() as session:
            # 执行简单查询
            result = await session.execute(text("SELECT version()"))
            version = result.scalar()
            
            print("✅ 数据库连接成功！")
            print(f"PostgreSQL 版本: {version}")
            return True
            
    except Exception as e:
        print(f"❌ 数据库连接失败: {str(e)}")
        return False


if __name__ == "__main__":
    success = asyncio.run(test_database_connection())
    sys.exit(0 if success else 1)

