import logging
from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
import time

# Configurar logging estándar de consultas SQL
logging.basicConfig()
logging.getLogger('sqlalchemy.engine').setLevel(logging.INFO)

@event.listens_for(Engine, "before_cursor_execute")
def before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    conn.info.setdefault('query_start_time', []).append(time.time())

@event.listens_for(Engine, "after_cursor_execute")
def after_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    total = time.time() - conn.info['query_start_time'].pop(-1)
    if total > 0.5:  # Log consultas que toman más de 500ms
        logger.warning(f"Consulta lenta detectada: {total:.3f}s - {statement[:100]}...")
