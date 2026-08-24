from functools import lru_cache
import redis
from infrastructure.config import settings


@lru_cache
def get_redis_client() -> redis.Redis:
    return redis.Redis(
        host=settings.redis_host,
        port=settings.redis_port,
        db=settings.redis_db,
        password=settings.redis_password or None,
        decode_responses=True,
    )


@lru_cache
def get_redis_saver():
    """LangGraph Redis checkpoint持久化（不带decode_responses，因为需要二进制）
    如果Redis不可用，返回None，由调用方降级为MemorySaver
    """
    try:
        from langgraph.checkpoint.redis import RedisSaver
        client = redis.Redis(
            host=settings.redis_host,
            port=settings.redis_port,
            db=settings.redis_db,
            password=settings.redis_password or None,
        )
        # 测试连接
        client.ping()
        return RedisSaver(client)
    except (ImportError, redis.ConnectionError, Exception):
        return None
