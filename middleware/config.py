from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
import redis
import os

# Configuración genérica de Redis para rate limiting
redis_client = redis.Redis(
    host=os.getenv('REDIS_HOST', 'localhost'),
    port=int(os.getenv('REDIS_PORT', 6379)),
    db=int(os.getenv('REDIS_DB', 0)),
    decode_responses=True
)

# Limiter genérico con configuración estándar
limiter = Limiter(
    key_func=get_remote_address,
    storage_uri=f"redis://{redis_client.connection_pool.connection_kwargs['host']}:{redis_client.connection_pool.connection_kwargs['port']}"
)

RATE_LIMIT_CONFIGS = {
       "tipo_d": {
        "busquedas_catalogo": "300/minute",
        "consultas_stock": "200/minute",
        "transacciones": "60/minute"
    }
}