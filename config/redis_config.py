import redis
from typing import Optional
import json
import pickle
from functools import wraps

class RedisManager:
    def __init__(self, host: str = "localhost", port: int = 6379, db: int = 0):
        self.redis_client = redis.Redis(
            host=host,
            port=port,
            db=db,
            decode_responses=True
        )

    def set_cache(self, key: str, value: any, expire: int = 3600):
        """Almacenar valor en cache con expiración"""
        serialized_value = json.dumps(value) if isinstance(value, (dict, list)) else str(value)
        return self.redis_client.setex(key, expire, serialized_value)

    def get_cache(self, key: str) -> Optional[any]:
        """Obtener valor del cache"""
        value = self.redis_client.get(key)
        if value:
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value
        return None

    def delete_cache(self, key: str) -> bool:
        """Eliminar clave del cache"""
        return bool(self.redis_client.delete(key))

    def clear_pattern(self, pattern: str):
        """Eliminar todas las claves que coincidan con el patrón"""
        keys = self.redis_client.keys(pattern)
        if keys:
            return self.redis_client.delete(*keys)
        return 0

# Instancia global
redis_manager = RedisManager()