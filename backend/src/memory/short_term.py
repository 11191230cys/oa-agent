import json
import time
from typing import Optional, List, Dict
from infrastructure.redis import get_redis_client


class _MemoryStore:
    """内存存储fallback，Redis不可用时使用"""
    def __init__(self):
        self._data = {}
        self._expiry = {}
        self._locks = {}

    def _is_expired(self, key):
        if key in self._expiry and self._expiry[key] < time.time():
            self._data.pop(key, None)
            self._expiry.pop(key, None)
            return True
        return False

    def rpush(self, key, value):
        self._is_expired(key)
        if key not in self._data:
            self._data[key] = []
        self._data[key].append(value)

    def lrange(self, key, start, end):
        self._is_expired(key)
        lst = self._data.get(key, [])
        if start < 0:
            start = max(0, len(lst) + start)
        if end < 0:
            end = len(lst) + end + 1
        return lst[start:end]

    def setex(self, key, ttl, value):
        self._data[key] = value
        self._expiry[key] = time.time() + ttl

    def get(self, key):
        self._is_expired(key)
        return self._data.get(key)

    def delete(self, key):
        self._data.pop(key, None)
        self._expiry.pop(key, None)

    def expire(self, key, ttl):
        if key in self._data:
            self._expiry[key] = time.time() + ttl

    def set(self, key, value, ex=None, nx=False):
        if nx and key in self._data and not self._is_expired(key):
            return False
        self._data[key] = value
        if ex:
            self._expiry[key] = time.time() + ex
        return True

    def exists(self, key):
        return 1 if (key in self._data and not self._is_expired(key)) else 0


class ShortTermMemory:
    """基于Redis的短期会话记忆，Redis不可用时降级为内存存储"""

    def __init__(self):
        try:
            self.redis = get_redis_client()
            self.redis.ping()
            self._use_memory = False
        except Exception:
            self.redis = _MemoryStore()
            self._use_memory = True
        self.ttl = 60 * 60 * 24 * 7  # 7天

    def _key(self, session_id: str, suffix: str) -> str:
        return f"session:{session_id}:{suffix}"

    def add_message(self, session_id: str, role: str, content: str, metadata: dict = None):
        msg = {"role": role, "content": content, "metadata": metadata or {}}
        self.redis.rpush(self._key(session_id, "messages"), json.dumps(msg, ensure_ascii=False))
        self.redis.expire(self._key(session_id, "messages"), self.ttl)

    def get_messages(self, session_id: str, limit: int = 50) -> List[Dict]:
        items = self.redis.lrange(self._key(session_id, "messages"), -limit, -1)
        return [json.loads(i) for i in items] if items else []

    def save_context(self, session_id: str, context: Dict):
        self.redis.setex(self._key(session_id, "context"), self.ttl, json.dumps(context, ensure_ascii=False))

    def get_context(self, session_id: str) -> Optional[Dict]:
        data = self.redis.get(self._key(session_id, "context"))
        return json.loads(data) if data else None

    def clear(self, session_id: str):
        for suffix in ("messages", "context"):
            self.redis.delete(self._key(session_id, suffix))

    # === 单用户串行锁 ===
    def acquire_lock(self, user_id: str, ttl: int = 1800) -> bool:
        """获取用户级串行锁，成功返回True"""
        key = f"lock:user:{user_id}"
        return bool(self.redis.set(key, "1", ex=ttl, nx=True))

    def release_lock(self, user_id: str):
        self.redis.delete(f"lock:user:{user_id}")

    def is_locked(self, user_id: str) -> bool:
        return self.redis.exists(f"lock:user:{user_id}") > 0


short_term_memory = ShortTermMemory()
