"""Recomendaciones ordenadas por fecha (RN-05)."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Iterable

from .especificaciones import ContextoDeUrgencia, NivelEs, VenceEnAlMas
from .modelos import Actividad, Nivel

DIAS_URGENTE = 3
ES_URGENTE = NivelEs(Nivel.ALTA) & VenceEnAlMas(DIAS_URGENTE)      # RN-05: carga Alta y vence en <= 3 días


@dataclass(frozen=True)
class Recomendacion:
    actividad: Actividad
    dias_restantes: int
    resaltada: bool


def recomendar(actividades: Iterable[Actividad], hoy: date,
               nivel: Nivel | None) -> list[Recomendacion]:
    pend = sorted((a for a in actividades if not a.completada),
                  key=lambda a: (a.fecha_limite, a.id))
    res = []
    for a in pend:
        dias = (a.fecha_limite - hoy).days
        res.append(Recomendacion(a, dias, ES_URGENTE.es_satisfecha_por(ContextoDeUrgencia(nivel, dias))))
    return res
