import pytest
import asyncio
from fastapi.testclient import TestClient
from main import app

class TestRateLimiting:
    """Tests genéricos de rate limiting"""

    def setup_method(self):
        self.client = TestClient(app)

    def test_rate_limit_tipo_a(self):
        """Verifica límites para endpoints Tipo A"""

        # Hacer 100 requests (límite para Tipo A)
        responses = []
        for i in range(105):  # 5 más del límite
            response = self.client.get("/entidades")
            responses.append(response.status_code)

        # Los primeros 100 deberían ser exitosos
        successful_requests = [r for r in responses[:100] if r == 200]
        assert len(successful_requests) == 100

        # Los últimos 5 deberían ser bloqueados
        blocked_requests = [r for r in responses[100:] if r == 429]
        assert len(blocked_requests) == 5

    def test_rate_limit_different_endpoints(self):
        """Verifica que diferentes tipos tienen límites diferentes"""

        # Tipo B debería permitir más requests que Tipo A
        tipo_a_responses = []
        for i in range(150):
            response = self.client.get("/entidades")
            tipo_a_responses.append(response.status_code)

        tipo_b_responses = []
        for i in range(150):
            response = self.client.get("/recursos/disponibilidad")
            tipo_b_responses.append(response.status_code)

        # Tipo B debería tener más requests exitosos
        tipo_a_successful = len([r for r in tipo_a_responses if r == 200])
        tipo_b_successful = len([r for r in tipo_b_responses if r == 200])

        assert tipo_b_successful > tipo_a_successful

    def test_security_middleware_blocks_suspicious_requests(self):
        """Verifica que el middleware de seguridad funciona"""

        # Request con path traversal
        response = self.client.get("/entidades/../../../etc/passwd")
        assert response.status_code == 400

        # Request con patrón XSS
        response = self.client.get("/entidades?query=<script>alert('xss')</script>")
        assert response.status_code == 400

        # Request con patrón SQL injection
        response = self.client.get("/entidades?id=1 UNION SELECT * FROM users")
        assert response.status_code == 400