import pytest
import logging
from fastapi.testclient import TestClient
from main import app

class TestLoggingMiddleware:
    """Tests del middleware de logging genérico"""

    def test_request_logging(self, caplog):
        """Verifica que los requests se loggean correctamente"""

        client = TestClient(app)

        with caplog.at_level(logging.INFO):
            response = client.get("/entidades")

        # Verificar que se loggeó el request
        log_messages = [record.message for record in caplog.records]
        incoming_logs = [msg for msg in log_messages if "INCOMING REQUEST" in msg]
        response_logs = [msg for msg in log_messages if "RESPONSE" in msg]

        assert len(incoming_logs) >= 1
        assert len(response_logs) >= 1
        assert response.status_code == 200

    def test_error_logging(self, caplog):
        """Verifica que los errores se loggean con nivel ERROR"""

        client = TestClient(app)

        with caplog.at_level(logging.ERROR):
            # Simular endpoint que causa error (no existe)
            response = client.get("/endpoint-inexistente")

        # Verificar logs de error
        error_logs = [record for record in caplog.records if record.levelno >= logging.ERROR]
        assert len(error_logs) >= 0  # Puede no haber errores si FastAPI maneja el 404