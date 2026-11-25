"""Guía 8 (SW III): entidad con identidad, objetos de valor inmutables y tabla de transiciones (T-01 a T-09 del DDS).

Tres pruebas pedidas por la guía: transición aceptada, transición inválida y caso de frontera.
"""
import dataclasses
import unittest
from datetime import date

from atempo.datos.sesiones import SesionDemo
from atempo.dominio.calculadora import CalculadoraDeCarga
from atempo.dominio.errores import ActividadIncompleta, ErrorNoEncontrado, HorasInvalidas
from atempo.dominio.modelos import Actividad, Nivel, validar_horas
from atempo.dominio.priorizador import DIAS_URGENTE, recomendar

HOY = date(2026, 11, 10)


def actividad(id=1, horas=2.0, completada=False, fecha=date(2026, 11, 20)):
    return Actividad(id, "Taller", fecha, horas, completada, 1)


class TestTransiciones(unittest.TestCase):
    def test_aceptada_t02_pendiente_a_completada_conserva_la_identidad(self):
        a = actividad(id=42)
        b = a.marcar_completada()
        self.assertEqual((b.id, b.completada), (42, True))
        self.assertFalse(a.completada)                     # el objeto original no cambia (inmutable)
        self.assertEqual(CalculadoraDeCarga().calcular([b], 10).horas_pendientes, 0)     # RN-04

    def test_aceptada_t03_y_t09_reabrir_y_repetir_son_idempotentes(self):
        a = actividad()
        self.assertEqual(a.marcar_completada().marcar_completada(), a.marcar_completada())
        self.assertEqual(a.reabrir(), a)

    def test_invalida_t07_sobre_una_actividad_eliminada_se_rechaza_sin_cambiar_nada(self):
        s = SesionDemo(hoy=date(2026, 11, 1))
        s.eliminar_actividad(1)
        antes = s.actividades()
        with self.assertRaises(ErrorNoEncontrado):
            s.cambiar_estado(1, True)
        self.assertEqual(s.actividades(), antes)

    def test_invalida_t08_dato_invalido_no_construye_la_entidad(self):
        for kwargs, error in (({"horas": 0}, HorasInvalidas), ({"horas": -1}, HorasInvalidas),
                              ({"horas": True}, HorasInvalidas), ({"horas": None}, ActividadIncompleta)):
            with self.assertRaises(error, msg=kwargs):
                actividad(**kwargs)

    def test_la_entidad_no_se_muta_desde_fuera(self):
        a = actividad()
        with self.assertRaises(dataclasses.FrozenInstanceError):
            a.completada = True


class TestFrontera(unittest.TestCase):
    def test_frontera_de_urgencia_a_3_dias_se_resalta_y_a_4_no(self):
        """Equivale al «instante exacto de expiración»: RN-05 usa <= 3 días con carga Alta."""
        for dias, esperado in ((2, True), (3, True), (4, False)):
            a = actividad(fecha=date(2026, 11, 10 + dias))
            self.assertEqual(recomendar([a], HOY, Nivel.ALTA)[0].resaltada, esperado, dias)
        self.assertEqual(DIAS_URGENTE, 3)

    def test_frontera_de_horas_estimadas_cero_no_y_una_centesima_si(self):
        with self.assertRaises(HorasInvalidas):
            actividad(horas=0)
        self.assertEqual(actividad(horas=0.01).horas_estimadas, 0.01)

    def test_frontera_de_horas_disponibles_0_y_24_si_24_01_no(self):
        self.assertEqual((validar_horas(0), validar_horas(24)), (0.0, 24.0))
        with self.assertRaises(HorasInvalidas):
            validar_horas(24.01)


class TestObjetosDeValor(unittest.TestCase):
    def test_resultado_de_carga_se_compara_por_valor(self):
        c = CalculadoraDeCarga()
        a, b = c.calcular([actividad(horas=8)], 10), c.calcular([actividad(id=99, horas=8)], 10)
        self.assertEqual(a, b)                             # mismo valor, no misma identidad
        self.assertIsNot(a, b)
        with self.assertRaises(dataclasses.FrozenInstanceError):
            a.porcentaje = 1

    def test_dos_actividades_distintas_con_los_mismos_datos_no_son_la_misma_entidad(self):
        self.assertNotEqual(actividad(id=1), actividad(id=2))

    def test_hallazgo_la_igualdad_de_actividad_compara_todos_los_campos_no_solo_el_id(self):
        """Hallazgo de la guía 8: una entidad se identifica por su id, pero el dataclass compara todos los campos.

        Dos estados de la misma actividad son «distintos» para ==. Quien necesite identidad debe comparar por .id.
        Se documenta con una prueba; no se cambió el comportamiento para no alterar el producto.
        """
        a = actividad(id=5)
        b = a.marcar_completada()
        self.assertEqual(a.id, b.id)
        self.assertNotEqual(a, b)
