from sqlalchemy import Index, text,Any
from typing import List, Dict

class GenericIndexOptimizer:
    """Optimizador genérico de índices para tipos universales"""

    def __init__(self, db_session):
        self.db = db_session

    def create_standard_indexes(self) -> Dict[str, List[str]]:
        """Crea índices estándar para patrones genéricos comunes"""

        created_indexes = {
           
            "tipo_d": []
        }
       
        # Índices genéricos Tipo D - Catálogo de elementos
        tipo_d_indexes = [
            "CREATE INDEX IF NOT EXISTS idx_elemento_stock ON elemento_catalogo (stock, categoria)",
            "CREATE INDEX IF NOT EXISTS idx_elemento_precio ON elemento_catalogo (precio_min, precio_max)",
            "CREATE INDEX IF NOT EXISTS idx_elemento_busqueda ON elemento_catalogo (nombre, descripcion)"
        ]

        # Ejecutar creación de índices por tipo
        index_groups = {
            
            "tipo_d": tipo_d_indexes
        }

        for tipo, indexes in index_groups.items():
            for index_sql in indexes:
                try:
                    self.db.execute(text(index_sql))
                    created_indexes[tipo].append(index_sql.split()[5])  # Extraer nombre del índice
                except Exception as e:
                    print(f"Error creando índice {tipo}: {e}")

        self.db.commit()
        return created_indexes

    def analyze_index_usage(self) -> Dict[str, Any]:
        """Analiza el uso de índices genéricos existentes"""

        # Consulta genérica para PostgreSQL
        index_usage_query = """
        SELECT
            schemaname,
            tablename,
            indexname,
            idx_scan as scan_count,
            idx_tup_read as tuples_read,
            idx_tup_fetch as tuples_fetched
        FROM pg_stat_user_indexes
        WHERE schemaname = 'public'
        ORDER BY idx_scan DESC;
        """

        try:
            result = self.db.execute(text(index_usage_query))
            return {
                'indices_mas_usados': [dict(row) for row in result.fetchall()],
                'recomendacion': 'Mantener índices con scan_count > 100, considerar eliminar índices no utilizados'
            }
        except Exception:
            # Fallback para SQLite o otras bases de datos
            return {
                'indices_mas_usados': [],
                'recomendacion': 'Monitorear manualmente el uso de índices según el tipo de base de datos'
            }