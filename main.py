from fastapi import FastAPI, Response
from fastapi.responses import HTMLResponse
from monitoring.metrics_collector import GenericMetricsCollector
from monitoring.alerting_system import GenericAlertingSystem
from monitoring.dashboard import GenericPerformanceDashboard
import asyncio
import threading

app = FastAPI(title="API con Monitoreo Avanzado")

# Inicializar sistemas de monitoreo
metrics_collector = GenericMetricsCollector(collection_interval=30)
alerting_system = GenericAlertingSystem(metrics_collector)
dashboard = GenericPerformanceDashboard(metrics_collector, alerting_system)

# Iniciar recolección automática
metrics_collector.start_collection()

# Handler personalizado para alertas críticas
def critical_alert_handler(alert):
    if alert.severity.value == "critical":
        print(f"🚨 ALERTA CRÍTICA: {alert.title}")
        # Aquí podrías enviar email, Slack, etc.

alerting_system.add_alert_handler(critical_alert_handler)

# Middleware para capturar métricas
@app.middleware("http")
async def metrics_middleware(request, call_next):
    start_time = time.time()

    # Determinar tipo de endpoint
    endpoint_type = "tipo_a"  # Default
    if "/recursos" in request.url.path:
        endpoint_type = "tipo_b"
    elif "/usuarios" in request.url.path:
        endpoint_type = "tipo_c"
    elif "/catalogo" in request.url.path:
        endpoint_type = "tipo_d"

    try:
        response = await call_next(request)

        # Registrar tiempo de respuesta
        response_time = time.time() - start_time
        metrics_collector.record_response_time(endpoint_type, response_time)

        # Registrar error si status code >= 400
        if response.status_code >= 400:
            metrics_collector.record_error(endpoint_type)

        return response

    except Exception as e:
        # Registrar error de excepción
        metrics_collector.record_error(endpoint_type)
        raise e

# Endpoints de monitoreo
@app.get("/monitoring/dashboard", response_class=HTMLResponse)
async def performance_dashboard():
    """Dashboard interactivo de performance"""
    return dashboard.generate_dashboard_html(hours=2)

@app.get("/monitoring/metrics")
async def get_metrics():
    """API de métricas en formato JSON"""
    return metrics_collector.get_performance_summary(minutes=60)

@app.get("/monitoring/alerts")
async def get_alerts():
    """API de alertas activas"""
    return alerting_system.get_alert_dashboard_data()

@app.get("/monitoring/health")
async def monitoring_health():
    """Estado del sistema de monitoreo"""
    return {
        "metrics_collector": "running" if metrics_collector.is_collecting else "stopped",
        "snapshots_count": len(metrics_collector.snapshots),
        "active_alerts": len(alerting_system.active_alerts),
        "system_status": "healthy"
    }

# Tarea en background para verificar alertas
async def alert_checker():
    while True:
        try:
            alerting_system.check_performance_alerts()
            await asyncio.sleep(60)  # Verificar cada minuto
        except Exception as e:
            print(f"Error en verificación de alertas: {e}")

# Iniciar checker de alertas
@app.on_event("startup")
async def startup_event():
    asyncio.create_task(alert_checker())