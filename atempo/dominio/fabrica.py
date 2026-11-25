"""Fábrica de actividades: única regla de construcción desde datos externos (guía 9 de SW III, principio SRP).

Antes, SesionDemo y SesionSQLite repetían este código (fecha, materia y estado previo); cada cambio de regla había que
hacerlo en dos clases y las dos ya habían divergido (materia_id con tipos raros).
"""
from __future__ import annotations

from datetime import date
from typing import Callable

from .errores import ErrorDeDominio
from .modelos import Actividad


def fabricar_actividad(datos: dict, id: int, completada: bool, materia_existe: Callable[[int], bool]) -> Actividad:
    """Valida RN-01 (en la entidad) y la referencia a la materia; devuelve la entidad ya válida."""
    try:
        fecha = date.fromisoformat(str(datos.get("fecha_limite", "")))
    except ValueError:
        fecha = None
    materia_id = datos.get("materia_id")
    if materia_id is not None:
        if isinstance(materia_id, bool) or not isinstance(materia_id, int) or not materia_existe(materia_id):
            raise ErrorDeDominio("Selecciona una materia válida.")
    return Actividad(id, str(datos.get("nombre", "")), fecha, datos.get("horas_estimadas"), completada, materia_id)
