import logging
import time
import json
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from typing import Dict, Any
import uuid

class AdvancedLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware de logging avanzado para APIs genéricas"""

    def __init__(self, app, log_level: str = "INFO"):
        super().__init__(app)
        self.logger = self._setup_logger(log_level)

    def _setup_logger(self, log_level: str) -> logging.Logger:
        """Configura logger genérico con formato estándar"""

        logger = logging.getLogger("api_generic_logger")
        logger.setLevel(getattr(logging, log_level.upper()))

        # Formatter genérico para APIs
        formatter = logging.Formatter(
            '%(asctime)s | %(levelname)s | %(name)s | '
            'REQUEST_ID:%(request_id)s | %(message)s'
        )

        # Handler para archivo
        file_handler = logging.FileHandler('logs/api_requests.log')
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

        # Handler para consola
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

        return logger

    async def dispatch(self, request: Request, call_next):
        """Procesa requests y logs de forma genérica"""

        # Generar ID único para request
        request_id = str(uuid.uuid4())[:8]

        # Información genérica del request
        request_info = {
            'request_id': request_id,
            'method': request.method,
            'url': str(request.url),
            'client_ip': request.client.host,
            'user_agent': request.headers.get('user-agent', 'Unknown'),
            'content_type': request.headers.get('content-type', 'Unknown')
        }

        # Log de request entrante
        self.logger.info(
            f"INCOMING REQUEST | {request_info['method']} {request_info['url']} | "
            f"Client: {request_info['client_ip']}",
            extra={'request_id': request_id}
        )

        # Medir tiempo de procesamiento
        start_time = time.time()

        try:
            # Procesar request
            response = await call_next(request)

            # Calcular métricas
            process_time = time.time() - start_time

            # Información genérica de response
            response_info = {
                'status_code': response.status_code,
                'process_time_ms': round(process_time * 1000, 2),
                'response_size': len(response.body) if hasattr(response, 'body') else 0
            }

            # Log de response exitoso
            log_level = self._determine_log_level(response.status_code, process_time)

            self.logger.log(
                log_level,
                f"RESPONSE | {response_info['status_code']} | "
                f"{response_info['process_time_ms']}ms | "
                f"Size: {response_info['response_size']} bytes",
                extra={'request_id': request_id}
            )

            # Agregar headers de métricas genéricas
            response.headers["X-Process-Time"] = str(response_info['process_time_ms'])
            response.headers["X-Request-ID"] = request_id

            return response

        except Exception as e:
            # Log de error
            error_time = time.time() - start_time

            self.logger.error(
                f"REQUEST ERROR | {str(e)} | "
                f"Failed after {round(error_time * 1000, 2)}ms",
                extra={'request_id': request_id},
                exc_info=True
            )

            raise e

    def _determine_log_level(self, status_code: int, process_time: float) -> int:
        """Determina nivel de log basado en métricas genéricas"""

        if status_code >= 500:
            return logging.ERROR
        elif status_code >= 400:
            return logging.WARNING
        elif process_time > 2.0:  # Requests lentos
            return logging.WARNING
        else:
            return logging.INFO