"""Ejemplo ejecutable de la guía 6: los tres caminos del contrato registrar_actividad.
Uso (desde la raíz del repositorio): python scripts/ejemplo_registrar_actividad.py"""
import logging
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from atempo.datos.sqlite import Repositorio  # noqa: E402
from atempo.web import crear_app  # noqa: E402

logging.disable(logging.CRITICAL)
repo = Repositorio(":memory:")
c = crear_app(repo).test_client()
c.get("/api/v1/estado")
ok = {"nombre": "Taller SW III", "fecha_limite": "2026-11-30", "horas_estimadas": 3, "materia_id": 2}
n = lambda: len(c.get("/api/v1/estado").get_json()["actividades"])  # noqa: E731
print("estado inicial: actividades =", n())
r = c.post("/api/v1/actividades", json=ok)
print("1) éxito              ->", r.status_code, "| actividades =", n())
r = c.post("/api/v1/actividades", json={**ok, "horas_estimadas": 0})
print("2) rechazo por regla  ->", r.status_code, r.get_json(), "| actividades =", n())
repo.cerrar()
r = c.post("/api/v1/actividades", json=ok)
print("3) base no disponible ->", r.status_code, r.get_json())
