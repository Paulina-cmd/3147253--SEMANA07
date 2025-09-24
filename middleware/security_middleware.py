from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from typing import List, Dict, Set
import re
import hashlib
import time

class GenericSecurityMiddleware(BaseHTTPMiddleware):
    """Middleware de seguridad genérico con protecciones estándar"""

    def __init__(self, app, config: Dict = None):
        super().__init__(app)
        self.config = config or self._default_security_config()
        self.blocked_ips: Set[str] = set()
        self.request_history: Dict[str, List[float]] = {}

    def _default_security_config(self) -> Dict:
        """Configuración de seguridad por defecto genérica"""
        return {
            'max_request_size': 10 * 1024 * 1024,  # 10MB
            'blocked_user_agents': [
                r'.*bot.*', r'.*crawler.*', r'.*spider.*', r'.*scraper.*'
            ],
            'rate_limit_threshold': 100,  # requests per minute
            'suspicious_patterns': [
                r'.*\.\./.*',  # Path traversal
                r'.*<script.*>.*',  # XSS básico
                r'.*union.*select.*',  # SQL injection básico
                r'.*drop.*table.*'  # SQL injection destructivo
            ],
            'allowed_methods': ['GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'OPTIONS'],
            'cors_origins': ['http://localhost:3000', 'http://localhost:8080']
        }

    async def dispatch(self, request: Request, call_next):
        """Aplica verificaciones de seguridad genéricas"""

        client_ip = request.client.host

        # 1. Verificar IP bloqueada
        if client_ip in self.blocked_ips:
            raise HTTPException(status_code=403, detail="IP address blocked")

        # 2. Verificar tamaño de request
        content_length = request.headers.get('content-length')
        if content_length and int(content_length) > self.config['max_request_size']:
            raise HTTPException(status_code=413, detail="Request too large")

        # 3. Verificar User-Agent sospechoso
        user_agent = request.headers.get('user-agent', '')
        if self._is_blocked_user_agent(user_agent):
            raise HTTPException(status_code=403, detail="Blocked user agent")

        # 4. Verificar método HTTP permitido
        if request.method not in self.config['allowed_methods']:
            raise HTTPException(status_code=405, detail="Method not allowed")

        # 5. Verificar patrones sospechosos en URL
        if self._contains_suspicious_patterns(str(request.url)):
            self._add_to_blocked_ips(client_ip)
            raise HTTPException(status_code=400, detail="Suspicious request pattern")

        # 6. Rate limiting básico por IP
        if self._is_rate_limited(client_ip):
            raise HTTPException(status_code=429, detail="Rate limit exceeded")

        # 7. Agregar headers de seguridad genéricos
        response = await call_next(request)
        self._add_security_headers(response)

        return response

    def _is_blocked_user_agent(self, user_agent: str) -> bool:
        """Verifica si el User-Agent está en la lista de bloqueados"""
        for pattern in self.config['blocked_user_agents']:
            if re.match(pattern, user_agent, re.IGNORECASE):
                return True
        return False

    def _contains_suspicious_patterns(self, url: str) -> bool:
        """Detecta patrones sospechosos en la URL"""
        url_lower = url.lower()
        for pattern in self.config['suspicious_patterns']:
            if re.search(pattern, url_lower):
                return True
        return False

    def _is_rate_limited(self, client_ip: str) -> bool:
        """Implementa rate limiting básico por IP"""
        current_time = time.time()

        # Inicializar historial si no existe
        if client_ip not in self.request_history:
            self.request_history[client_ip] = []

        # Limpiar requests antiguos (más de 1 minuto)
        self.request_history[client_ip] = [
            req_time for req_time in self.request_history[client_ip]
            if current_time - req_time < 60
        ]

        # Verificar límite
        if len(self.request_history[client_ip]) >= self.config['rate_limit_threshold']:
            return True

        # Registrar request actual
        self.request_history[client_ip].append(current_time)
        return False

    def _add_to_blocked_ips(self, ip: str):
        """Agrega IP a lista de bloqueados"""
        self.blocked_ips.add(ip)
        # En un sistema real, esto se persistiría en Redis o base de datos

    def _add_security_headers(self, response):
        """Agrega headers de seguridad estándar"""
        security_headers = {
            'X-Content-Type-Options': 'nosniff',
            'X-Frame-Options': 'DENY',
            'X-XSS-Protection': '1; mode=block',
            'Strict-Transport-Security': 'max-age=31536000; includeSubDomains',
            'Referrer-Policy': 'strict-origin-when-cross-origin',
            'Content-Security-Policy': "default-src 'self'",
            'X-API-Version': '1.0.0'
        }

        for header, value in security_headers.items():
            response.headers[header] = value