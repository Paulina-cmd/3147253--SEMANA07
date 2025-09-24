from functools import wraps
from config.redis_config import redis_manager
import hashlib

def cache_result(expire: int = 3600, key_prefix: str = "api"):
    """Decorador para cachear resultados de funciones"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Generar clave única basada en función y parámetros
            func_name = func.__name__
            args_str = str(args) + str(sorted(kwargs.items()))
            key_hash = hashlib.md5(args_str.encode()).hexdigest()[:8]
            cache_key = f"{key_prefix}:{func_name}:{key_hash}"

            # Intentar obtener del cache
            cached_result = redis_manager.get_cache(cache_key)
            if cached_result is not None:
                return cached_result

            # Ejecutar función y cachear resultado
            result = await func(*args, **kwargs)
            redis_manager.set_cache(cache_key, result, expire)

            return result
        return wrapper
    return decorator