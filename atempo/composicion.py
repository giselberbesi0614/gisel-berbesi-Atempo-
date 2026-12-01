"""Raíz de composición: único lugar que decide qué implementación de datos se usa (guía 5 de SW III).

La capa web recibe un gestor ya construido y no importa ninguna clase de la capa de datos.
"""
from __future__ import annotations

import os

from .datos.sesiones import GestorDeSesiones
from .datos.sqlite import Repositorio


def construir_gestor(ruta: str | None = None):
    """Con ATEMPO_DB (o `ruta`) los datos de cada sesión se guardan en SQLite; sin ella viven en memoria."""
    ruta = ruta or os.environ.get("ATEMPO_DB")
    return Repositorio(ruta) if ruta else GestorDeSesiones()
