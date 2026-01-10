"""
工具脚本：测试 Redis 连接
"""
import sys
from src.config.redis import sync_redis_client


def test_redis_connection():
    """测试 Redis 连接"""
    print("🔍 测试 Redis 连接...")
    
    try:
        # Ping Redis
        response = sync_redis_client.ping()
        
        if response:
            print("✅ Redis 连接成功！")
            
            # 测试读写
            sync_redis_client.set("test_key", "test_value")
            value = sync_redis_client.get("test_key")
            print(f"读写测试: {value}")
            sync_redis_client.delete("test_key")
            
            return True
        else:
            print("❌ Redis 连接失败")
            return False
            
    except Exception as e:
        print(f"❌ Redis 连接错误: {str(e)}")
        return False


if __name__ == "__main__":
    success = test_redis_connection()
    sys.exit(0 if success else 1)

