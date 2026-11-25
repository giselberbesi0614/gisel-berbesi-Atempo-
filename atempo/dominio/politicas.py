"""Políticas de clasificación del nivel de carga (patrón Strategy, guía 3 de SW III).

El consumidor (CalculadoraDeCarga) solo conoce este contrato: recibe un porcentaje y devuelve un Nivel.
Los umbrales de RN-03 siguen siendo una decisión pendiente del cliente (DP-01 del DDS), por eso se pueden cambiar
sin tocar el cálculo.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from .modelos import Nivel

UMBRAL_MEDIA = 50   # Baja: < 50
UMBRAL_ALTA = 80    # Media: 50..80 inclusive; Alta: > 80


class PoliticaDeClasificacion(Protocol):
    """Contrato: clasificar(p) para cualquier p >= 0; umbral_media y umbral_alta delimitan el entero mostrado."""
    umbral_media: float
    umbral_alta: float

    def clasificar(self, porcentaje: float) -> Nivel: ...


@dataclass(frozen=True)
class PoliticaPorUmbrales:
    """Baja por debajo de umbral_media; Media hasta umbral_alta inclusive; Alta por encima."""
    umbral_media: float = UMBRAL_MEDIA
    umbral_alta: float = UMBRAL_ALTA

    def __post_init__(self):
        if not 0 < self.umbral_media < self.umbral_alta:
            raise ValueError("Se exige 0 < umbral_media < umbral_alta.")

    def clasificar(self, porcentaje: float) -> Nivel:
        if porcentaje < self.umbral_media:
            return Nivel.BAJA
        if porcentaje <= self.umbral_alta:
            return Nivel.MEDIA
        return Nivel.ALTA


POLITICA_RN03 = PoliticaPorUmbrales()
