import json
from typing import Any, Optional

import redis.asyncio as redis

from src.core.config import settings


class Cache:
    def __init__(self):
        self.redis = redis.from_url(settings.REDIS_URL)

    async def get(self, key: str) -> Optional[Any]:
        value = await self.redis.get(key)
        if value:
            return json.loads(value)
        return None

    async def set(self, key: str, value: Any, expire: int = 300) -> bool:
        return await self.redis.setex(key, expire, json.dumps(value))

    async def delete(self, key: str) -> bool:
        return await self.redis.delete(key)

    async def clear_pattern(self, pattern: str) -> int:
        keys = await self.redis.keys(pattern)
        if keys:
            return await self.redis.delete(*keys)
        return 0


# Глобальный экземпляр кэша
cache = Cache()
