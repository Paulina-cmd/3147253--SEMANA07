import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
from typing import Dict, Any, List
from datetime import datetime, timedelta
import json

# Definir los umbrales de performance para cada tipo
PERFORMANCE_THRESHOLDS = {
    'tipo_a': {'error_rate_max': 0.05},
    'tipo_b': {'error_rate_max': 0.05},
    'tipo_c': {'error_rate_max': 0.05},
    'tipo_d': {'error_rate_max': 0.05}
}

class GenericPerformanceDashboard:
    """Dashboard interactivo genérico para métricas de API"""

    def __init__(self, metrics_collector, alerting_system):
        self.metrics_collector = metrics_collector
        self.alerting_system = alerting_system

    def generate_dashboard_html(self, hours: int = 2) -> str:
        """Genera dashboard HTML completo con gráficos interactivos"""

        # Obtener datos
        summary = self.metrics_collector.get_performance_summary(minutes=hours * 60)
        alert_data = self.alerting_system.get_alert_dashboard_data()

        # Crear gráficos
        response_time_chart = self._create_response_time_chart()
        system_metrics_chart = self._create_system_metrics_chart()
        error_rate_chart = self._create_error_rate_chart()
        throughput_chart = self._create_throughput_chart()

        # Generar HTML
        html_template = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>API Performance Dashboard - Métricas Genéricas</title>
            <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }}
                .dashboard-header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                                   color: white; padding: 20px; border-radius: 10px; margin-bottom: 20px; }}
                .metrics-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 20px; }}
                .metric-card {{ background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
                .chart-container {{ background: white; padding: 20px; border-radius: 10px;
                                   box-shadow: 0 2px 10px rgba(0,0,0,0.1); margin-bottom: 20px; }}
                .alert-badge {{ display: inline-block; padding: 5px 10px; border-radius: 15px;
                               color: white; font-size: 12px; margin: 5px; }}
                .alert-critical {{ background-color: #dc3545; }}
                .alert-warning {{ background-color: #ffc107; color: #000; }}
                .summary-stats {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 15px; }}
                .stat-item {{ text-align: center; }}
                .stat-value {{ font-size: 2em; font-weight: bold; color: #333; }}
                .stat-label {{ color: #666; margin-top: 5px; }}
            </style>
        </head>
        <body>
            <div class="dashboard-header">
                <h1>🚀 API Performance Dashboard</h1>
                <p>Monitoreo en tiempo real de métricas genéricas por tipo A/B/C/D</p>
                <p>Última actualización: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            </div>

            <div class="metrics-grid">
                <div class="metric-card">
                    <h3>📊 Resumen de Performance</h3>
                    <div class="summary-stats">
                        {self._generate_summary_stats_html(summary)}
                    </div>
                </div>

                <div class="metric-card">
                    <h3>🚨 Alertas Activas</h3>
                    <div>
                        <p>Total: {alert_data['alert_summary']['total_active']} alertas activas</p>
                        {self._generate_alerts_html(alert_data)}
                    </div>
                </div>
            </div>

            <div class="chart-container">
                <h3>⏱️ Tiempos de Respuesta por Tipo</h3>
                <div id="response-time-chart"></div>
            </div>

            <div class="chart-container">
                <h3>💻 Métricas del Sistema</h3>
                <div id="system-metrics-chart"></div>
            </div>

            <div class="metrics-grid">
                <div class="chart-container">
                    <h3>❌ Tasa de Errores</h3>
                    <div id="error-rate-chart"></div>
                </div>

                <div class="chart-container">
                    <h3>📈 Throughput</h3>
                    <div id="throughput-chart"></div>
                </div>
            </div>

            <script>
                {response_time_chart}
                {system_metrics_chart}
                {error_rate_chart}
                {throughput_chart}

                // Auto-refresh cada 30 segundos
                setTimeout(function(){{
                    location.reload();
                }}, 30000);
            </script>
        </body>
        </html>
        """

        return html_template

    def _create_response_time_chart(self) -> str:
        """Crea gráfico de tiempos de respuesta por tipo"""

        # Obtener datos de tiempos de respuesta
        chart_data = []
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4']

        for i, (tipo, times) in enumerate(self.metrics_collector.response_times.items()):
            if times:
                recent_times = times[-50:]  # Últimos 50 requests
                chart_data.append({
                    'x': list(range(len(recent_times))),
                    'y': recent_times,
                    'name': f'Tipo {tipo[-1].upper()}',
                    'type': 'scatter',
                    'mode': 'lines+markers',
                    'line': {'color': colors[i % len(colors)]}
                })

        chart_json = json.dumps(chart_data)

        return f"""
        Plotly.newPlot('response-time-chart', {chart_json}, {{
            title: 'Tiempos de Respuesta (Últimos 50 requests)',
            xaxis: {{ title: 'Request #' }},
            yaxis: {{ title: 'Tiempo (segundos)' }},
            height: 400
        }});
        """

    def _create_system_metrics_chart(self) -> str:
        """Crea gráfico de métricas del sistema"""

        # Obtener datos históricos del sistema
        recent_snapshots = self.metrics_collector.snapshots[-60:]  # Última hora

        if not recent_snapshots:
            return "document.getElementById('system-metrics-chart').innerHTML = 'No hay datos disponibles';"

        timestamps = [s.timestamp for s in recent_snapshots]
        cpu_data = [s.cpu_percent for s in recent_snapshots]
        memory_data = [s.memory_percent for s in recent_snapshots]

        chart_data = [
            {
                'x': timestamps,
                'y': cpu_data,
                'name': 'CPU %',
                'type': 'scatter',
                'mode': 'lines',
                'line': {'color': '#FF6B6B'}
            },
            {
                'x': timestamps,
                'y': memory_data,
                'name': 'Memoria %',
                'type': 'scatter',
                'mode': 'lines',
                'line': {'color': '#4ECDC4'}
            }
        ]

        chart_json = json.dumps(chart_data, default=str)

        return f"""
        Plotly.newPlot('system-metrics-chart', {chart_json}, {{
            title: 'Uso de Recursos del Sistema',
            xaxis: {{ title: 'Tiempo' }},
            yaxis: {{ title: 'Porcentaje (%)', range: [0, 100] }},
            height: 400
        }});
        """

    def _create_error_rate_chart(self) -> str:
        """Crea gráfico de tasa de errores"""

        error_data = []
        for tipo in ['tipo_a', 'tipo_b', 'tipo_c', 'tipo_d']:
            responses = len(self.metrics_collector.response_times[tipo])
            errors = self.metrics_collector.error_counts[tipo]
            error_rate = (errors / responses * 100) if responses > 0 else 0

            error_data.append({
                'tipo': f'Tipo {tipo[-1].upper()}',
                'error_rate': error_rate,
                'threshold': PERFORMANCE_THRESHOLDS[tipo]['error_rate_max'] * 100
            })

        chart_data = [
            {
                'x': [d['tipo'] for d in error_data],
                'y': [d['error_rate'] for d in error_data],
                'name': 'Tasa de Errores',
                'type': 'bar',
                'marker': {'color': '#FF6B6B'}
            },
            {
                'x': [d['tipo'] for d in error_data],
                'y': [d['threshold'] for d in error_data],
                'name': 'Umbral Máximo',
                'type': 'scatter',
                'mode': 'markers',
                'marker': {'color': '#FFA500', 'size': 10, 'symbol': 'line-ew'}
            }
        ]

        chart_json = json.dumps(chart_data)

        return f"""
        Plotly.newPlot('error-rate-chart', {chart_json}, {{
            title: 'Tasa de Errores por Tipo',
            xaxis: {{ title: 'Tipo de Endpoint' }},
            yaxis: {{ title: 'Porcentaje de Errores (%)' }},
            height: 300
        }});
        """

    def _create_throughput_chart(self) -> str:
        """Crea gráfico de throughput por tipo"""

        throughput_data = []
        for tipo in ['tipo_a', 'tipo_b', 'tipo_c', 'tipo_d']:
            responses = len(self.metrics_collector.response_times[tipo])
            # Calcular throughput por minuto (asumiendo datos de última hora)
            throughput = responses  # requests en el período analizado

            throughput_data.append({
                'x': [f'Tipo {tipo[-1].upper()}'],
                'y': [throughput],
                'name': f'Tipo {tipo[-1].upper()}',
                'type': 'bar'
            })

        chart_json = json.dumps(throughput_data)

        return f"""
        Plotly.newPlot('throughput-chart', {chart_json}, {{
            title: 'Throughput por Tipo de Endpoint',
            xaxis: {{ title: 'Tipo de Endpoint' }},
            yaxis: {{ title: 'Requests en Período' }},
            height: 300
        }});
        """

    def _generate_summary_stats_html(self, summary: Dict[str, Any]) -> str:
        """Genera HTML para estadísticas de resumen"""

        if "error" in summary:
            return "<p>No hay datos suficientes</p>"

        performance_scores = summary.get("performance_score", {})
        overall_score = performance_scores.get("overall", 0)

        stats = [
            ("Score General", f"{overall_score:.1f}/100", "🎯"),
            ("Snapshots", summary.get("snapshots_count", 0), "📊"),
            ("CPU Promedio", f"{summary.get('system_metrics', {}).get('cpu', {}).get('avg', 0):.1f}%", "💻"),
            ("Memoria", f"{summary.get('system_metrics', {}).get('memory', {}).get('avg', 0):.1f}%", "🧠")
        ]

        html = ""
        for label, value, icon in stats:
            html += f"""
            <div class="stat-item">
                <div class="stat-value">{icon} {value}</div>
                <div class="stat-label">{label}</div>
            </div>
            """

        return html

    def _generate_alerts_html(self, alert_data: Dict[str, Any]) -> str:
        """Genera HTML para alertas activas"""

        if not alert_data["active_alerts"]:
            return "<p style='color: green;'>✅ No hay alertas activas</p>"

        html = ""
        for alert in alert_data["active_alerts"]:
            severity_class = f"alert-{alert['severity']}"
            html += f"""
            <div class="alert-badge {severity_class}">
                {alert['severity'].upper()}: {alert['title']}
            </div>
            """

        return html