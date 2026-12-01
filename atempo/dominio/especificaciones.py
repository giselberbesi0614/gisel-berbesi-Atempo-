"""Especificaciones combinables (patrón Specification, guía 13 de SW III).

Reemplazan la condición escrita en línea en el priorizador (RN-05) por criterios con nombre que se pueden combinar con
&, | y ~ y probar por separado, sin Flask ni base de datos.
"""
from __future__ import annotations

from dataclasses import dataclass

from .modelos import Nivel


@dataclass(frozen=True)
class ContextoDeUrgencia:
    """Lo que las especificaciones pueden ver de una actividad pendiente."""
    nivel: Nivel | None
    dias_restantes: int


class Especificacion:
    def es_satisfecha_por(self, c: ContextoDeUrgencia) -> bool:
        raise NotImplementedError

    def __and__(self, otra: "Especificacion") -> "Especificacion":
        return _Y(self, otra)

    def __or__(self, otra: "Especificacion") -> "Especificacion":
        return _O(self, otra)

    def __invert__(self) -> "Especificacion":
        return _No(self)


@dataclass(frozen=True)
class _Y(Especificacion):
    a: Especificacion
    b: Especificacion

    def es_satisfecha_por(self, c):
        return self.a.es_satisfecha_por(c) and self.b.es_satisfecha_por(c)


@dataclass(frozen=True)
class _O(Especificacion):
    a: Especificacion
    b: Especificacion

    def es_satisfecha_por(self, c):
        return self.a.es_satisfecha_por(c) or self.b.es_satisfecha_por(c)


@dataclass(frozen=True)
class _No(Especificacion):
    a: Especificacion

    def es_satisfecha_por(self, c):
        return not self.a.es_satisfecha_por(c)


@dataclass(frozen=True)
class NivelEs(Especificacion):
    nivel: Nivel

    def es_satisfecha_por(self, c):
        return c.nivel is self.nivel


@dataclass(frozen=True)
class VenceEnAlMas(Especificacion):
    """Cumple si faltan `dias` días o menos (las ya vencidas, con días negativos, también cumplen)."""
    dias: int

    def es_satisfecha_por(self, c):
        return c.dias_restantes <= self.dias
