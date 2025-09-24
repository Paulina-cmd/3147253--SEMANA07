from typing import List, Optional
from models.type_modelo import TipoRegistro
from config.redis_config import redis_manager
from utils.cache_decorator import cache_result

class TipoService:

    @staticmethod
    @cache_result(expire=3600, key_prefix="servicio")
    async def obtener_estadisticas_tipo(tipo_id: int) -> dict:
        """Obtener estadísticas de un tipo con cache"""
        cache_key = f"stats:tipo:{tipo_id}"

        # Verificar cache específico
        stats = redis_manager.get_cache(cache_key)
        if stats:
            return stats

        # Calcular estadísticas (simulación)
        estadisticas = {
            "tipo_id": tipo_id,
            "total_registros": 150 + tipo_id * 10,
            "registros_activos": 120 + tipo_id * 8,
            "ultimo_acceso": "2024-01-15",
            "categoria_mas_usada": f"Categoria-{tipo_id % 4 + 1}"
        }

        # Cache específico con TTL corto para datos dinámicos
        redis_manager.set_cache(cache_key, estadisticas, expire=900)

        return estadisticas

    @staticmethod
    async def obtener_lista_paginada(
        pagina: int = 1,
        por_pagina: int = 20,
        categoria: Optional[str] = None
    ) -> dict:
        """Lista paginada con cache inteligente"""
        cache_key = f"lista:pagina:{pagina}:por_pagina:{por_pagina}"
        if categoria:
            cache_key += f":categoria:{categoria}"

        resultado = redis_manager.get_cache(cache_key)
        if resultado:
            return resultado

        # Simular consulta BD con paginación
        inicio = (pagina - 1) * por_pagina
        items = []

        for i in range(por_pagina):
            item_id = inicio + i + 1
            items.append({
                "id": item_id,
                "nombre": f"Elemento-{item_id}",
                "tipo": f"Tipo-{item_id % 4 + 1}",
                "categoria": categoria or f"Cat-{item_id % 3 + 1}"
            })

        resultado = {
            "items": items,
            "total": 1000,  # Total simulado
            "pagina": pagina,
            "por_pagina": por_pagina,
            "total_paginas": 50
        }

        # Cache con TTL medio
        redis_manager.set_cache(cache_key, resultado, expire=1800)

        return resultado