from enum import Enum
from typing import Dict, Any, List, Callable
from dataclasses import dataclass
from datetime import datetime
import json
import logging

# Define thresholds for each endpoint type
PERFORMANCE_THRESHOLDS = {
    "api": {
        "response_time_p95": 0.5,      # seconds
        "error_rate_max": 0.01         # 1%
    },
    "db": {
        "response_time_p95": 1.0,      # seconds
        "error_rate_max": 0.02         # 2%
    },
    "cache": {
        "response_time_p95": 0.2,      # seconds
        "error_rate_max": 0.005        # 0.5%
    }
    # Add more endpoint types as needed
}

class AlertSeverity(Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"

@dataclass
class Alert:
    """Alerta genérica del sistema"""
    id: str
    severity: AlertSeverity
    title: str
    description: str
    timestamp: datetime
    metric_value: float
    threshold: float
    endpoint_type: str
    auto_resolve: bool = True

class GenericAlertingSystem:
    """Sistema inteligente de alertas para APIs genéricas"""

    def __init__(self, metrics_collector):
        self.metrics_collector = metrics_collector
        self.active_alerts: Dict[str, Alert] = {}
        self.alert_history: List[Alert] = []
        self.alert_handlers: List[Callable] = []
        self.logger = self._setup_logger()

    def _setup_logger(self) -> logging.Logger:
        """Configura logger para alertas"""
        logger = logging.getLogger("alerting_system")
        logger.setLevel(logging.INFO)

        handler = logging.FileHandler('logs/alerts.log')
        formatter = logging.Formatter(
            '%(asctime)s | %(levelname)s | ALERT | %(message)s'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

        return logger

    def add_alert_handler(self, handler: Callable[[Alert], None]):
        """Agrega handler personalizado para alertas"""
        self.alert_handlers.append(handler)

    def check_performance_alerts(self):
        """Verifica métricas y genera alertas automáticas"""

        summary = self.metrics_collector.get_performance_summary(minutes=5)

        if "error" in summary:
            return

        # Verificar tiempos de respuesta
        self._check_response_time_alerts(summary["response_time_metrics"])

        # Verificar tasas de error
        self._check_error_rate_alerts(summary["error_metrics"])

        # Verificar recursos del sistema
        self._check_system_resource_alerts(summary["system_metrics"])

        # Auto-resolver alertas si las condiciones mejoraron
        self._auto_resolve_alerts()

    def _check_response_time_alerts(self, metrics: Dict[str, Any]):
        """Verifica alertas de tiempo de respuesta"""

        for tipo, stats in metrics.items():
            if "p95" not in stats:
                continue

            p95_time = stats["p95"]
            threshold = PERFORMANCE_THRESHOLDS[tipo]["response_time_p95"]

            alert_id = f"response_time_{tipo}"

            if p95_time > threshold * 1.5:  # 150% del umbral = crítico
                self._create_alert(
                    alert_id,
                    AlertSeverity.CRITICAL,
                    f"Tiempo de respuesta crítico en {tipo}",
                    f"P95 de {p95_time:.3f}s excede umbral crítico de {threshold * 1.5:.3f}s",
                    p95_time,
                    threshold * 1.5,
                    tipo
                )
            elif p95_time > threshold:  # 100% del umbral = warning
                self._create_alert(
                    alert_id,
                    AlertSeverity.WARNING,
                    f"Tiempo de respuesta elevado en {tipo}",
                    f"P95 de {p95_time:.3f}s excede umbral de {threshold:.3f}s",
                    p95_time,
                    threshold,
                    tipo
                )

    def _check_error_rate_alerts(self, error_metrics: Dict[str, Any]):
        """Verifica alertas de tasa de errores"""

        for tipo, stats in error_metrics["by_type"].items():
            error_rate = stats["error_rate"]
            threshold = PERFORMANCE_THRESHOLDS[tipo]["error_rate_max"]

            alert_id = f"error_rate_{tipo}"

            if error_rate > threshold * 3:  # 300% del umbral = crítico
                self._create_alert(
                    alert_id,
                    AlertSeverity.CRITICAL,
                    f"Tasa de errores crítica en {tipo}",
                    f"Tasa de {error_rate:.3%} excede umbral crítico de {threshold * 3:.3%}",
                    error_rate,
                    threshold * 3,
                    tipo
                )
            elif error_rate > threshold:
                self._create_alert(
                    alert_id,
                    AlertSeverity.WARNING,
                    f"Tasa de errores elevada en {tipo}",
                    f"Tasa de {error_rate:.3%} excede umbral de {threshold:.3%}",
                    error_rate,
                    threshold,
                    tipo
                )

    def _check_system_resource_alerts(self, system_metrics: Dict[str, Any]):
        """Verifica alertas de recursos del sistema"""

        # CPU
        cpu_avg = system_metrics["cpu"]["avg"]
        if cpu_avg > 90:
            self._create_alert(
                "system_cpu",
                AlertSeverity.CRITICAL,
                "Uso crítico de CPU",
                f"CPU promedio de {cpu_avg:.1f}% excede 90%",
                cpu_avg,
                90,
                "system"
            )
        elif cpu_avg > 80:
            self._create_alert(
                "system_cpu",
                AlertSeverity.WARNING,
                "Uso elevado de CPU",
                f"CPU promedio de {cpu_avg:.1f}% excede 80%",
                cpu_avg,
                80,
                "system"
            )

        # Memoria
        memory_avg = system_metrics["memory"]["avg"]
        if memory_avg > 90:
            self._create_alert(
                "system_memory",
                AlertSeverity.CRITICAL,
                "Uso crítico de memoria",
                f"Memoria promedio de {memory_avg:.1f}% excede 90%",
                memory_avg,
                90,
                "system"
            )
        elif memory_avg > 85:
            self._create_alert(
                "system_memory",
                AlertSeverity.WARNING,
                "Uso elevado de memoria",
                f"Memoria promedio de {memory_avg:.1f}% excede 85%",
                memory_avg,
                85,
                "system"
            )

    def _create_alert(self, alert_id: str, severity: AlertSeverity, title: str,
                     description: str, metric_value: float, threshold: float,
                     endpoint_type: str):
        """Crea nueva alerta o actualiza existente"""

        alert = Alert(
            id=alert_id,
            severity=severity,
            title=title,
            description=description,
            timestamp=datetime.now(),
            metric_value=metric_value,
            threshold=threshold,
            endpoint_type=endpoint_type
        )

        # Si es nueva alerta, notificar
        if alert_id not in self.active_alerts:
            self.active_alerts[alert_id] = alert
            self.alert_history.append(alert)
            self._notify_alert(alert)

    def _auto_resolve_alerts(self):
        """Auto-resuelve alertas cuando las condiciones mejoran"""

        to_resolve = []

        for alert_id, alert in self.active_alerts.items():
            if not alert.auto_resolve:
                continue

            # Verificar si la condición se resolvió
            resolved = False

            if alert.endpoint_type != "system":
                # Verificar métricas específicas del tipo
                recent_times = self.metrics_collector.response_times[alert.endpoint_type][-10:]
                if recent_times:
                    recent_avg = sum(recent_times) / len(recent_times)
                    if "response_time" in alert_id and recent_avg <= alert.threshold:
                        resolved = True

            if resolved:
                to_resolve.append(alert_id)

        # Resolver alertas
        for alert_id in to_resolve:
            resolved_alert = self.active_alerts.pop(alert_id)
            self.logger.info(f"Auto-resolved alert: {resolved_alert.title}")

    def _notify_alert(self, alert: Alert):
        """Notifica alerta a todos los handlers registrados"""

        # Log de la alerta
        self.logger.log(
            logging.CRITICAL if alert.severity == AlertSeverity.CRITICAL else logging.WARNING,
            f"{alert.title} | {alert.description} | Value: {alert.metric_value:.3f}"
        )

        # Ejecutar handlers personalizados
        for handler in self.alert_handlers:
            try:
                handler(alert)
            except Exception as e:
                self.logger.error(f"Error en alert handler: {e}")

    def get_alert_dashboard_data(self) -> Dict[str, Any]:
        """Genera datos para dashboard de alertas"""

        return {
            "active_alerts": [
                {
                    "id": alert.id,
                    "severity": alert.severity.value,
                    "title": alert.title,
                    "description": alert.description,
                    "timestamp": alert.timestamp.isoformat(),
                    "metric_value": alert.metric_value,
                    "threshold": alert.threshold,
                    "endpoint_type": alert.endpoint_type
                }
                for alert in self.active_alerts.values()
            ],
            "alert_summary": {
                "total_active": len(self.active_alerts),
                "critical": len([a for a in self.active_alerts.values()
                               if a.severity == AlertSeverity.CRITICAL]),
                "warning": len([a for a in self.active_alerts.values()
                              if a.severity == AlertSeverity.WARNING]),
                "last_24h": len([a for a in self.alert_history
                               if (datetime.now() - a.timestamp).total_seconds() < 86400])
            }
        }