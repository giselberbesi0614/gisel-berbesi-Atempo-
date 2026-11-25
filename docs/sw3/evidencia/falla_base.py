"""Recorrido con la base no disponible (entorno de prueba): se cierra la conexión SQLite con la app en marcha."""
import sys, logging
sys.path.insert(0, "/home/claude/atempo_sw3")
from atempo.datos.sqlite import Repositorio
from atempo.web import crear_app
logging.disable(logging.CRITICAL)
repo = Repositorio("/tmp/g1/falla.db")
app = crear_app(repo)
c = app.test_client()
r = c.get("/api/v1/estado"); print("1) base disponible  GET /api/v1/estado ->", r.status_code)
repo.cerrar()                                           # la dependencia deja de estar disponible
for m, u, b in (("GET", "/api/v1/estado", None), ("POST", "/api/v1/actividades",
        {"nombre": "X", "fecha_limite": "2026-11-30", "horas_estimadas": 2, "materia_id": 1}), ("GET", "/salud", None)):
    r = c.open(u, method=m, json=b)
    print(f"2) base caída       {m} {u} -> HTTP {r.status_code} | content-type: {r.content_type} | cuerpo: {r.get_data(as_text=True)[:70]!r}")
