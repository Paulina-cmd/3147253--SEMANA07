from prometheus_client import Counter, Histogram, Gauge, CollectorRegistry
import time
import psutil

# Registry personalizado para métricas
custom_registry = CollectorRegistry()

# Métricas estándar para APIs genéricas
METRICS = {
    # Contadores de requests por tipo
    'requests_total': Counter(
        'api_requests_total',
        'Total de requests por endpoint y método',
        ['endpoint_type', 'method', 'status_code'],
        registry=custom_registry
    ),

    # Histograma de tiempo de respuesta
    'response_time': Histogram(
        'api_response_time_seconds',
        'Tiempo de respuesta por tipo de endpoint',
        ['endpoint_type'],
        buckets=[0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0],
        registry=custom_registry
    ),

    # Gauge para recursos del sistema
    'system_cpu': Gauge(
        'system_cpu_usage_percent',
        'Uso de CPU del sistema',
        registry=custom_registry
    ),

    'system_memory': Gauge(
        'system_memory_usage_percent',
        'Uso de memoria del sistema',
        registry=custom_registry
    ),

    'active_connections': Gauge(
        'api_active_connections',
        'Conexiones activas por tipo',
        ['connection_type'],
        registry=custom_registry
    ),

    # Métricas específicas por tipo genérico
    'business_operations': Counter(
        'business_operations_total',
        'Operaciones de negocio por tipo genérico',
        ['operation_type', 'business_type'],
        registry=custom_registry
    )
}

# Configuración de umbrales estándar
PERFORMANCE_THRESHOLDS = {
    
    "tipo_d": {
        "response_time_p95": 0.2,  # 200ms (búsquedas rápidas)
        "error_rate_max": 0.01,    # 1%
        "throughput_min": 300      # 300 req/min
    }
}