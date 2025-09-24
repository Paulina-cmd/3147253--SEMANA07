from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from config.redis_config import redis_manager
from utils.cache_decorator import cache_result
from datetime import datetime
from typing import List, Optional

Base = declarative_base()

class TipoRegistro(Base):
    __tablename__ = "tipos_registro"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    descripcion = Column(Text)
    categoria = Column(String(50))
    activo = Column(Boolean, default=True)
    fecha_creacion = Column(DateTime, default=datetime.utcnow)

    @classmethod
    @cache_result(expire=1800, key_prefix="tipo_registro")
    async def obtener_por_categoria(cls, categoria: str) -> List[dict]:
        """Obtener registros por categoría con cache"""
        # Simulación de consulta BD
        registros = [
            {"id": 1, "nombre": f"Tipo A-{categoria}", "categoria": categoria},
            {"id": 2, "nombre": f"Tipo B-{categoria}", "categoria": categoria},
            {"id": 3, "nombre": f"Tipo C-{categoria}", "categoria": categoria}
        ]
        return registros

    @classmethod
    async def invalidar_cache_categoria(cls, categoria: str):
        """Invalidar cache de una categoría específica"""
        pattern = f"tipo_registro:obtener_por_categoria:*{categoria}*"
        return redis_manager.clear_pattern(pattern)