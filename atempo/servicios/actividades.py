"""Servicio de aplicación: registrar una actividad (UC-02 del DDS; guía 6 de SW III).

Contrato (ver docs/contratos/registrar_actividad.md):
  entrada : dict con nombre, fecha_limite (AAAA-MM-DD), horas_estimadas (> 0) y materia_id existente.
  salida  : ActividadRegistrada (DTO; no expone la entidad Actividad ni objetos del motor de datos).
  errores : ErrorDeDominio (negocio: RN-01/RN-02, materia inexistente)      -> la capa web responde 400
            DatosNoDisponibles (técnico: la fuente de datos falló)           -> la capa web responde 503
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from ..dominio.modelos import Actividad


class AlmacenDeActividades(Protocol):
    """Puerto que este servicio necesita; lo define el consumidor y lo cumple cualquier sesión de datos."""
    def guardar_actividad(self, datos: dict, id: int | None = None) -> Actividad: ...


@dataclass(frozen=True)
class ActividadRegistrada:
    id: int
    nombre: str
    fecha_limite: str
    horas_estimadas: float
    materia_id: int
    estado: str = "pendiente"


def registrar_actividad(almacen: AlmacenDeActividades, datos: dict) -> ActividadRegistrada:
    a = almacen.guardar_actividad(datos)
    return ActividadRegistrada(a.id, a.nombre.strip(), a.fecha_limite.isoformat(), a.horas_estimadas, a.materia_id)
