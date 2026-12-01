"""Puertos del dominio (DIP): el contrato de lectura que los servicios consumen y los adaptadores cumplen.

Vive en el dominio (no en datos) para que servicios -> datos deje de existir (guía 7 de SW III)."""
from __future__ import annotations

from typing import Protocol

from .modelos import Actividad, Materia


class FuenteDeDatos(Protocol):
    def materias(self) -> list[Materia]: ...
    def actividades(self) -> list[Actividad]: ...
    def disponibilidad(self) -> dict[str, float]: ...
    def horas_disponibles(self) -> float: ...
