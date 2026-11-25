"""Cálculo de la carga académica (RN-03, RN-04)."""
from __future__ import annotations

import math
from typing import Iterable

from .modelos import Actividad, Nivel, ResultadoCarga
from .politicas import (POLITICA_RN03, UMBRAL_ALTA, UMBRAL_MEDIA,  # noqa: F401  (se reexportan)
                        PoliticaDeClasificacion)


class CalculadoraDeCarga:
    """Solo calcula; no genera textos ni accede a datos. La clasificación la decide una política (Strategy)."""

    def __init__(self, politica: PoliticaDeClasificacion | None = None):
        self.politica = politica or POLITICA_RN03

    def calcular(self, actividades: Iterable[Actividad],
                 horas_disponibles: float) -> ResultadoCarga:
        pendientes = sum(a.horas_estimadas for a in actividades
                         if not a.completada)           # RN-04
        if not horas_disponibles or horas_disponibles <= 0:
            return ResultadoCarga(None, None, pendientes, horas_disponibles or 0)
        porcentaje = pendientes / horas_disponibles * 100
        return ResultadoCarga(self.politica.clasificar(porcentaje), porcentaje,
                              pendientes, horas_disponibles)

    @staticmethod
    def _clasificar(p: float) -> Nivel:
        """Se conserva para las pruebas previas al refactor: clasifica con la política de RN-03."""
        return POLITICA_RN03.clasificar(p)


def porcentaje_para_mostrar(nivel: Nivel, p: float,
                            politica: PoliticaDeClasificacion = POLITICA_RN03) -> int:
    """Corrige BUG-001: el entero mostrado nunca contradice el nivel (con los umbrales de la política usada)."""
    r = math.floor(p + 0.5)
    media, alta = math.ceil(politica.umbral_media), math.floor(politica.umbral_alta)
    if nivel is Nivel.ALTA:
        return max(r, alta + 1)
    if nivel is Nivel.BAJA:
        return min(r, media - 1)
    return min(max(r, media), alta)
