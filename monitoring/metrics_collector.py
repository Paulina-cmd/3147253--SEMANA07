import time
import psutil
import threading
from typing import Dict, Any, List
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import json

# Umbrales de performance por tipo de endpoint
PERFORMANCE_THRESHOLDS = {
    "tipo_a": {"response_time_p95": 1.0, "error_rate_max": 0.05},
    "tipo_b": {"response_time_p95": 2.0, "error_rate_max": 0.10},
    "tipo_c": {"response_time_p95": 1.5, "error_rate_max": 0.07},
    "tipo_d": {"response_time_p95": 2.5, "error_rate_max": 0.12},
}

@dataclass
class PerformanceSnapshot:
    """Snapshot genérico de performance del sistema"""
    timestamp: float
    cpu_percent: float
    memory_percent: float
    disk_io_read: int
    disk_io_write: int
    network_sent: int
    network_recv: int
    active_threads: int
    response_times: Dict[str, List[float]]
    error_counts: Dict[str, int]

class GenericMetricsCollector:
    """Recolector avanzado de métricas para APIs genéricas"""

    def __init__(self, collection_interval: int = 30):
        self.collection_interval = collection_interval
        self.snapshots: List[PerformanceSnapshot] = []
        self.response_times: Dict[str, List[float]] = {
            'tipo_a': [], 'tipo_b': [], 'tipo_c': [], 'tipo_d': []
        }
        self.error_counts: Dict[str, int] = {
            'tipo_a': 0, 'tipo_b': 0, 'tipo_c': 0, 'tipo_d': 0
        }
        self.is_collecting = False
        self.collection_thread = None

    def start_collection(self):
        """Inicia recolección automática de métricas"""
        if not self.is_collecting:
            self.is_collecting = True
            self.collection_thread = threading.Thread(target=self._collect_loop)
            self.collection_thread.daemon = True
            self.collection_thread.start()

    def stop_collection(self):
        """Detiene recolección de métricas"""
        self.is_collecting = False
        if self.collection_thread:
            self.collection_thread.join()

    def _collect_loop(self):
        """Loop principal de recolección"""
        while self.is_collecting:
            try:
                snapshot = self._create_snapshot()
                self.snapshots.append(snapshot)

                # Mantener solo últimas 24 horas de datos
                cutoff_time = time.time() - (24 * 60 * 60)
                self.snapshots = [s for s in self.snapshots if s.timestamp > cutoff_time]

                time.sleep(self.collection_interval)
            except Exception as e:
                print(f"Error en recolección de métricas: {e}")

    def _create_snapshot(self) -> PerformanceSnapshot:
        """Crea snapshot actual del sistema"""

        # Métricas del sistema
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk_io = psutil.disk_io_counters()
        network_io = psutil.net_io_counters()

        # Métricas de la aplicación
        active_threads = threading.active_count()

        return PerformanceSnapshot(
            timestamp=time.time(),
            cpu_percent=cpu_percent,
            memory_percent=memory.percent,
            disk_io_read=disk_io.read_bytes if disk_io else 0,
            disk_io_write=disk_io.write_bytes if disk_io else 0,
            network_sent=network_io.bytes_sent if network_io else 0,
            network_recv=network_io.bytes_recv if network_io else 0,
            active_threads=active_threads,
            response_times=dict(self.response_times),
            error_counts=dict(self.error_counts)
        )

    def record_response_time(self, endpoint_type: str, response_time: float):
        """Registra tiempo de respuesta por tipo de endpoint"""
        if endpoint_type in self.response_times:
            self.response_times[endpoint_type].append(response_time)

            # Mantener solo últimos 1000 tiempos por tipo
            if len(self.response_times[endpoint_type]) > 1000:
                self.response_times[endpoint_type] = self.response_times[endpoint_type][-1000:]

    def record_error(self, endpoint_type: str):
        """Registra error por tipo de endpoint"""
        if endpoint_type in self.error_counts:
            self.error_counts[endpoint_type] += 1

    def get_performance_summary(self, minutes: int = 60) -> Dict[str, Any]:
        """Genera resumen de performance de los últimos N minutos"""

        cutoff_time = time.time() - (minutes * 60)
        recent_snapshots = [s for s in self.snapshots if s.timestamp > cutoff_time]

        if not recent_snapshots:
            return {"error": "No hay datos suficientes para el período solicitado"}

        # Calcular estadísticas agregadas
        summary = {
            "period_minutes": minutes,
            "snapshots_count": len(recent_snapshots),
            "system_metrics": self._calculate_system_summary(recent_snapshots),
            "response_time_metrics": self._calculate_response_time_summary(),
            "error_metrics": self._calculate_error_summary(),
            "performance_score": self._calculate_performance_score(),
            "recommendations": self._generate_recommendations()
        }

        return summary

    def _calculate_system_summary(self, snapshots: List[PerformanceSnapshot]) -> Dict[str, Any]:
        """Calcula resumen de métricas del sistema"""

        cpu_values = [s.cpu_percent for s in snapshots]
        memory_values = [s.memory_percent for s in snapshots]

        return {
            "cpu": {
                "avg": sum(cpu_values) / len(cpu_values),
                "max": max(cpu_values),
                "min": min(cpu_values)
            },
            "memory": {
                "avg": sum(memory_values) / len(memory_values),
                "max": max(memory_values),
                "min": min(memory_values)
            },
            "threads": {
                "avg": sum(s.active_threads for s in snapshots) / len(snapshots),
                "max": max(s.active_threads for s in snapshots)
            }
        }

    def _calculate_response_time_summary(self) -> Dict[str, Any]:
        """Calcula resumen de tiempos de respuesta por tipo"""

        summary = {}
        for tipo, times in self.response_times.items():
            if times:
                times_sorted = sorted(times)
                n = len(times_sorted)

                summary[tipo] = {
                    "avg": sum(times) / len(times),
                    "min": min(times),
                    "max": max(times),
                    "p50": times_sorted[n // 2],
                    "p90": times_sorted[int(n * 0.9)] if n > 10 else times_sorted[-1],
                    "p95": times_sorted[int(n * 0.95)] if n > 20 else times_sorted[-1],
                    "p99": times_sorted[int(n * 0.99)] if n > 100 else times_sorted[-1],
                    "count": n
                }
            else:
                summary[tipo] = {"count": 0}

        return summary

    def _calculate_error_summary(self) -> Dict[str, Any]:
        """Calcula resumen de errores por tipo"""

        total_responses = sum(len(times) for times in self.response_times.values())
        total_errors = sum(self.error_counts.values())

        error_summary = {
            "total_errors": total_errors,
            "total_responses": total_responses,
            "overall_error_rate": total_errors / total_responses if total_responses > 0 else 0,
            "by_type": {}
        }

        for tipo in self.error_counts:
            type_responses = len(self.response_times[tipo])
            type_errors = self.error_counts[tipo]

            error_summary["by_type"][tipo] = {
                "errors": type_errors,
                "responses": type_responses,
                "error_rate": type_errors / type_responses if type_responses > 0 else 0
            }

        return error_summary

    def _calculate_performance_score(self) -> Dict[str, Any]:
        """Calcula score genérico de performance (0-100)"""

        scores = {}

        for tipo in ['tipo_a', 'tipo_b', 'tipo_c', 'tipo_d']:
            score = 100  # Comenzar con score perfecto

            # Penalizar por tiempo de respuesta
            if self.response_times[tipo]:
                times = sorted(self.response_times[tipo])
                p95_time = times[int(len(times) * 0.95)] if len(times) > 20 else times[-1]
                threshold = PERFORMANCE_THRESHOLDS[tipo]["response_time_p95"]

                if p95_time > threshold:
                    penalty = min(50, (p95_time - threshold) / threshold * 100)
                    score -= penalty

            # Penalizar por tasa de errores
            type_responses = len(self.response_times[tipo])
            type_errors = self.error_counts[tipo]

            if type_responses > 0:
                error_rate = type_errors / type_responses
                threshold = PERFORMANCE_THRESHOLDS[tipo]["error_rate_max"]

                if error_rate > threshold:
                    penalty = min(30, (error_rate - threshold) / threshold * 100)
                    score -= penalty

            scores[tipo] = max(0, round(score, 1))

        # Score general
        all_scores = [s for s in scores.values() if s > 0]
        scores["overall"] = sum(all_scores) / len(all_scores) if all_scores else 0

        return scores

    def _generate_recommendations(self) -> List[str]:
        """Genera recomendaciones automáticas de optimización"""

        recommendations = []

        # Análisis de CPU
        recent_snapshots = self.snapshots[-10:] if len(self.snapshots) >= 10 else self.snapshots
        if recent_snapshots:
            avg_cpu = sum(s.cpu_percent for s in recent_snapshots) / len(recent_snapshots)

            if avg_cpu > 80:
                recommendations.append("CPU alta: Considerar optimización de consultas o escalado horizontal")
            elif avg_cpu < 20:
                recommendations.append("CPU baja: Posible sobre-provisionamiento de recursos")

        # Análisis de tiempos de respuesta
        for tipo, times in self.response_times.items():
            if times:
                avg_time = sum(times) / len(times)
                threshold = PERFORMANCE_THRESHOLDS[tipo]["response_time_p95"]

                if avg_time > threshold:
                    recommendations.append(f"{tipo}: Tiempos de respuesta altos - revisar caching y consultas DB")

        # Análisis de errores
        for tipo, error_count in self.error_counts.items():
            responses = len(self.response_times[tipo])
            if responses > 0:
                error_rate = error_count / responses
                threshold = PERFORMANCE_THRESHOLDS[tipo]["error_rate_max"]

                if error_rate > threshold:
                    recommendations.append(f"{tipo}: Tasa de errores alta - revisar validaciones y manejo de excepciones")

        return recommendations
