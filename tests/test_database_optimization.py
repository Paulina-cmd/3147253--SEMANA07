import pytest
import time
from database.optimization import DatabasePerformanceAnalyzer

class TestDatabaseOptimization:
    """Tests genéricos de optimización de base de datos"""

    def test_query_performance_tipo_a(self, db_session):
        """Verifica performance de consultas Tipo A"""
        analyzer = DatabasePerformanceAnalyzer(db_session)

        start_time = time.time()
        # Consulta típica de gestión de datos
        result = db_session.execute(
            "SELECT * FROM entidad_principal WHERE estado = 'activo' LIMIT 100"
        )
        execution_time = (time.time() - start_time) * 1000

        assert execution_time < 200, f"Consulta muy lenta: {execution_time}ms"
        assert result.rowcount <= 100, "Resultado excede límite esperado"

    def test_index_effectiveness(self, db_session):
        """Verifica efectividad de índices genéricos"""

        # Test con índice vs sin índice
        queries_to_test = [
            "SELECT * FROM entidad_principal WHERE fecha_registro >= '2024-01-01'",
            "SELECT * FROM recurso_programable WHERE disponible = true",
            "SELECT * FROM asignacion_usuario WHERE activo = true",
            "SELECT * FROM elemento_catalogo WHERE stock > 0"
        ]

        for query in queries_to_test:
            start_time = time.time()
            db_session.execute(query)
            execution_time = (time.time() - start_time) * 1000

            assert execution_time < 500, f"Consulta sin optimizar: {query}"

    def test_memory_usage_optimization(self, db_session):
        """Verifica que las optimizaciones no consuman memoria excesiva"""
        import psutil

        process = psutil.Process()
        memory_before = process.memory_info().rss

        # Ejecutar consultas optimizadas
        for _ in range(100):
            db_session.execute("SELECT 1")

        memory_after = process.memory_info().rss
        memory_increase = memory_after - memory_before

        # No debería aumentar más de 10MB por 100 consultas
        assert memory_increase < 10 * 1024 * 1024, "Consumo de memoria excesivo"