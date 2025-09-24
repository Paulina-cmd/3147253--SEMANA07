from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
import time

class CacheHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()

        response: Response = await call_next(request)

        process_time = time.time() - start_time

        # Agregar headers de cache según el endpoint
        if request.url.path.startswith("/api/tipos"):
            if "estadisticas" in request.url.path:
                # Cache corto para datos dinámicos
                response.headers["Cache-Control"] = "public, max-age=900"
            elif "lista" in request.url.path:
                # Cache medio para listas
                response.headers["Cache-Control"] = "public, max-age=1800"
            else:
                # Cache largo para datos estáticos
                response.headers["Cache-Control"] = "public, max-age=3600"

        response.headers["X-Process-Time"] = str(process_time)
        response.headers["X-Cache-Strategy"] = "Redis"

        return response