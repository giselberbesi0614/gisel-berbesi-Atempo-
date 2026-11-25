"""Guía 11 (SW III): invariantes y límite de consistencia del contexto «Carga académica».

Límite de consistencia = la sesión: Materia, Actividad y Disponibilidad se cambian solo a través de la sesión y cada
operación es todo o nada. Tres casos: transición, límite e intento inválido; más atomicidad en SQLite.
"""
import unittest
from datetime import date

from atempo.datos.sesiones import SesionDemo
from atempo.datos.sqlite import Repositorio, SesionSQLite
from atempo.dominio.errores import ErrorDeDominio

DIAS = ("Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo")


class _Invariantes:
    def crear(self):
        raise NotImplementedError

    def setUp(self):
        self.s = self.crear()

    def test_i1_no_se_elimina_una_materia_con_actividades_transicion_posterior_si(self):
        mid = self.s.materias()[0].id
        with self.assertRaises(ErrorDeDominio):                          # intento inválido
            self.s.eliminar_materia(mid)
        for a in [a for a in self.s.actividades() if a.materia_id == mid]:
            self.s.eliminar_actividad(a.id)
        self.s.eliminar_materia(mid)                                     # ahora la transición es válida
        self.assertNotIn(mid, [m.id for m in self.s.materias()])

    def test_i2_disponibilidad_limite_0_y_24_aceptados_y_rechazo_deja_todo_igual(self):
        self.s.guardar_disponibilidad({d: 24 if d == "Lunes" else 0 for d in DIAS})      # límite
        self.assertEqual(self.s.horas_disponibles(), 24.0)
        antes = self.s.disponibilidad()
        with self.assertRaises(ErrorDeDominio):                                          # inválido en el último día
            self.s.guardar_disponibilidad({**{d: 5 for d in DIAS}, "Domingo": 24.01})
        self.assertEqual(self.s.disponibilidad(), antes)

    def test_i3_una_actividad_completada_no_cuenta_horas_pendientes(self):
        from atempo.dominio.calculadora import CalculadoraDeCarga
        a = self.s.actividades()[0]
        antes = CalculadoraDeCarga().calcular(self.s.actividades(), self.s.horas_disponibles()).horas_pendientes
        if not a.completada:
            self.s.cambiar_estado(a.id, True)
            despues = CalculadoraDeCarga().calcular(self.s.actividades(), self.s.horas_disponibles()).horas_pendientes
            self.assertEqual(round(antes - despues, 6), a.horas_estimadas)


class TestInvariantesMemoria(_Invariantes, unittest.TestCase):
    def crear(self):
        return SesionDemo(hoy=date(2026, 11, 1))


class TestInvariantesSQLite(_Invariantes, unittest.TestCase):
    def crear(self):
        r = Repositorio(":memory:")
        self.addCleanup(r.cerrar)
        return SesionSQLite(r, "s", nueva=True, hoy=date(2026, 11, 1))

    def test_atomicidad_un_fallo_a_mitad_de_reiniciar_revierte_todo(self):
        """Integración: la transacción de reiniciar() borra e inserta; si falla en medio, no queda nada a medias."""
        antes = (self.s.materias(), self.s.actividades(), self.s.disponibilidad())
        self.s.cambiar_estado(1, True)
        modificado = (self.s.materias(), self.s.actividades(), self.s.disponibilidad())
        con = self.s.repo.con
        con.execute("CREATE TRIGGER falla_a_mitad BEFORE INSERT ON disponibilidad "
                    "BEGIN SELECT RAISE(ABORT, 'fallo simulado'); END")
        with self.assertRaises(Exception):
            self.s.reiniciar()
        con.execute("DROP TRIGGER falla_a_mitad")
        self.assertEqual((self.s.materias(), self.s.actividades(), self.s.disponibilidad()), modificado)
        self.assertNotEqual(modificado, antes)
