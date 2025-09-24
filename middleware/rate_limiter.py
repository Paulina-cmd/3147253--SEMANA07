from fastapi import Request, HTTPException
from slowapi import Limiter
from typing import Callable, Optional
import hashlib
import json

class IntelligentRateLimiter:
    """Rate limiter inteligente que ajusta límites según patrones de uso"""

    def __init__(self, redis_client, base_config: dict):
        self.redis = redis_client
        self.config = base_config
        self.limiter = Limiter(key_func=self._get_client_key)

    def _get_client_key(self, request: Request) -> str:
        """Genera clave única para identificar clientes de forma genérica"""

        # Combinar IP + User-Agent para mejor identificación
        client_ip = request.client.host
        user_agent = request.headers.get("user-agent", "unknown")

        # Hash para anonimizar pero mantener unicidad
        combined = f"{client_ip}:{user_agent}"
        return hashlib.md5(combined.encode()).hexdigest()[:16]

    def get_limit_for_endpoint(self, endpoint_path: str, request_type: str) -> str:
        """Obtiene límite apropiado según el tipo de endpoint genérico"""

        # Mapeo genérico de endpoints a tipos de límites
        endpoint_mappings = {
            

            # Tipo D - Catálogo de elementos
            "/catalogo/buscar": "busquedas_catalogo",
            "/stock": "consultas_stock",
            "/transacciones": "transacciones"
        }

        # Determinar tipo basado en el endpoint
        api_type = self._determine_api_type(endpoint_path)
        limit_type = endpoint_mappings.get(endpoint_path, "consultas_frecuentes")

        return self.config[api_type][limit_type]

    def _determine_api_type(self, endpoint_path: str) -> str:
        """Determina el tipo de API basado en patrones de endpoint"""

        if any(pattern in endpoint_path for pattern in ["/entidades", "/registros", "/datos"]):
            return "tipo_a"
        elif any(pattern in endpoint_path for pattern in ["/recursos", "/reservas", "/horarios"]):
            return "tipo_b"
        elif any(pattern in endpoint_path for pattern in ["/usuarios", "/asignaciones", "/perfiles"]):
            return "tipo_c"
        elif any(pattern in endpoint_path for pattern in ["/catalogo", "/stock", "/transacciones"]):
            return "tipo_d"
        else:
            return "tipo_a"  # Default

    def adaptive_limit_decorator(self, endpoint_path: str):
        """Decorador que aplica límites adaptativos según uso histórico"""

        def decorator(func):
            def wrapper(*args, **kwargs):
                request = kwargs.get('request') or args[0]

                # Obtener límite base
                base_limit = self.get_limit_for_endpoint(endpoint_path, "standard")

                # Ajustar según historial de uso (implementación genérica)
                adjusted_limit = self._adjust_limit_based_on_usage(
                    endpoint_path,
                    self._get_client_key(request),
                    base_limit
                )

                # Aplicar rate limiting con límite ajustado
                return self.limiter.limit(adjusted_limit)(func)(*args, **kwargs)

            return wrapper
        return decorator

    def _adjust_limit_based_on_usage(self, endpoint: str, client_key: str, base_limit: str) -> str:
        """Ajusta límites basado en patrones históricos de uso"""

        # Obtener historial de uso de los últimos 7 días
        usage_key = f"usage_history:{endpoint}:{client_key}"
        usage_data = self.redis.get(usage_key)

        if usage_data:
            usage_stats = json.loads(usage_data)
            avg_requests = usage_stats.get('avg_requests_per_hour', 0)

            # Ajustar límite basado en uso histórico (algoritmo genérico)
            if avg_requests > 100:  # Usuario intensivo
                multiplier = 1.5
            elif avg_requests < 10:  # Usuario ligero
                multiplier = 0.8
            else:
                multiplier = 1.0

            # Aplicar ajuste al límite base
            base_number = int(base_limit.split('/')[0])
            time_window = base_limit.split('/')[1]

            adjusted_number = int(base_number * multiplier)
            return f"{adjusted_number}/{time_window}"

        return base_limit