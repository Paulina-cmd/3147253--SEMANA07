from fastapi import APIRouter, Query, HTTPException
from services.type_service import TipoService
from config.redis_config import redis_manager
from typing import Optional

router = APIRouter(prefix="/api/tipos", tags=["Tipos"])

@router.get("/categoria/{categoria}")
async def obtener_por_categoria(categoria: str):
    """Endpoint con cache automático por decorador"""
    try:
        registros = await TipoRegistro.obtener_por_categoria(categoria)
        return {
            "status": "success",
            "data": registros,
            "cache_info": "Resultado puede estar cacheado"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/estadisticas/{tipo_id}")
async def obtener_estadisticas(tipo_id: int):
    """Estadísticas con cache optimizado"""
    try:
        stats = await TipoService.obtener_estadisticas_tipo(tipo_id)
        return {
            "status": "success",
            "data": stats,
            "timestamp": "2024-01-15T10:30:00Z"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/lista")
async def obtener_lista(
    pagina: int = Query(1, ge=1),
    por_pagina: int = Query(20, ge=1, le=100),
    categoria: Optional[str] = Query(None)
):
    """Lista paginada con cache inteligente"""
    try:
        resultado = await TipoService.obtener_lista_paginada(
            pagina, por_pagina, categoria
        )
        return {
            "status": "success",
            "data": resultado
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/cache/categoria/{categoria}")
async def invalidar_cache_categoria(categoria: str):
    """Endpoint para invalidar cache de categoría"""
    try:
        eliminados = await TipoRegistro.invalidar_cache_categoria(categoria)
        return {
            "status": "success",
            "message": f"Cache invalidado para categoría: {categoria}",
            "claves_eliminadas": eliminados
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/cache/all")
async def limpiar_todo_cache():
    """Limpiar todo el cache (usar con precaución)"""
    try:
        eliminados = redis_manager.clear_pattern("*")
        return {
            "status": "success",
            "message": "Todo el cache ha sido limpiado",
            "claves_eliminadas": eliminados
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))