"""
Redis 连接配置
"""
import redis.asyncio as aioredis
from redis import Redis
from .settings import settings


# 同步 Redis 客户端（用于 Celery）
def get_sync_redis() -> Redis:
    """获取同步 Redis 客户端"""
    return Redis.from_url(settings.redis_url, decode_responses=True)


# 异步 Redis 客户端（用于 FastAPI）
async def get_async_redis() -> aioredis.Redis:
    """获取异步 Redis 客户端"""
    return await aioredis.from_url(settings.redis_url, decode_responses=True)


# 全局同步客户端实例
sync_redis_client = get_sync_redis()

