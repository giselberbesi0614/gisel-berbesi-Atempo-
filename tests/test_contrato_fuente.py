"""Guías 7 y 9 (SW III): contrato compartido entre las implementaciones de datos (principio de sustitución de Liskov).

El MISMO conjunto de expectativas se ejecuta sobre SesionDemo (memoria) y SesionSQLite. Si una variante promete algo
distinto, la prueba lo revela.
"""
import unittest
from datetime import date

from atempo.datos.sesiones import SesionDemo
from atempo.datos.sqlite import Repositorio, SesionSQLite
from atempo.dominio.errores import ErrorDeDominio, ErrorNoEncontrado
from atempo.dominio.modelos import Actividad, Materia

DIAS = ("Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo")
HOY = date(2026, 11, 1)


class ContratoFuenteDeDatos:
    def crear(self):
        raise NotImplementedError

    def setUp(self):
        self.s = self.crear()

    def mid(self):
        return self.s.materias()[0].id

    def nueva(self, **k):
        return self.s.guardar_actividad({"nombre": "T", "fecha_limite": "2026-11-20", "horas_estimadas": 2,
                                         "materia_id": self.mid(), **k})

    # --- lectura
    def test_tipos_de_lectura(self):
        self.assertTrue(all(isinstance(m, Materia) for m in self.s.materias()))
        self.assertTrue(all(isinstance(a, Actividad) for a in self.s.actividades()))
        d = self.s.disponibilidad()
        self.assertEqual(tuple(d), DIAS)
        self.assertTrue(all(type(h) is float for h in d.values()), d)      # misma representación en ambas variantes
        self.assertIsInstance(self.s.horas_disponibles(), float)
        self.assertEqual(self.s.horas_disponibles(), sum(d.values()))

    # --- escritura que acepta
    def test_guardar_actividad_conserva_nombre_sin_espacios_sobrantes(self):
        a = self.nueva(nombre="  Taller  ")
        self.assertEqual(a.nombre, "Taller")
        self.assertEqual(next(x for x in self.s.actividades() if x.id == a.id).nombre, "Taller")

    def test_editar_conserva_estado_completada_y_normaliza_nombre(self):
        a = self.nueva()
        self.s.cambiar_estado(a.id, True)
        e = self.s.guardar_actividad({"nombre": "  Nuevo ", "fecha_limite": "2026-11-21", "horas_estimadas": 4,
                                      "materia_id": self.mid()}, a.id)
        self.assertEqual((e.id, e.nombre, e.completada), (a.id, "Nuevo", True))

    def test_cambiar_estado_idempotente(self):
        a = self.nueva()
        self.assertEqual(self.s.cambiar_estado(a.id, True), self.s.cambiar_estado(a.id, True))
        self.assertFalse(self.s.cambiar_estado(a.id, False).completada)

    # --- rechazos: mismo tipo de error y sin efecto
    def test_rechazos_no_cambian_el_estado(self):
        antes = (self.s.actividades(), self.s.materias(), self.s.disponibilidad())
        casos = [
            (ErrorDeDominio, lambda: self.nueva(nombre=" ")),
            (ErrorDeDominio, lambda: self.nueva(horas_estimadas=0)),
            (ErrorDeDominio, lambda: self.nueva(horas_estimadas=True)),
            (ErrorDeDominio, lambda: self.nueva(fecha_limite="no-es-fecha")),
            (ErrorDeDominio, lambda: self.nueva(materia_id=9999)),
            (ErrorDeDominio, lambda: self.s.guardar_materia({"nombre": ""})),
            (ErrorDeDominio, lambda: self.s.guardar_disponibilidad({"Lunes": 25})),
            (ErrorDeDominio, lambda: self.s.eliminar_materia(self.mid())),   # tiene actividades
            (ErrorNoEncontrado, lambda: self.s.cambiar_estado(9999, True)),
            (ErrorNoEncontrado, lambda: self.s.eliminar_actividad(9999)),
            (ErrorNoEncontrado, lambda: self.s.guardar_materia({"nombre": "X"}, 9999)),
        ]
        for esperado, f in casos:
            with self.assertRaises(esperado):
                f()
        self.assertEqual(antes, (self.s.actividades(), self.s.materias(), self.s.disponibilidad()))

    def test_materia_id_con_tipo_invalido_es_error_de_negocio_en_ambas_variantes(self):
        """Regresión de la guía 9: antes memoria daba 500 con [1], SQLite daba 503 con [1] y aceptaba '2' y True."""
        for raro in ("abc", "2", [1], {"a": 1}, 1.5, True, False):
            with self.assertRaises(ErrorDeDominio, msg=repr(raro)):
                self.nueva(materia_id=raro)

    def test_disponibilidad_todo_o_nada(self):
        base = self.s.disponibilidad()
        con_error = {d: 1 for d in DIAS}
        con_error["Domingo"] = -1
        with self.assertRaises(ErrorDeDominio):
            self.s.guardar_disponibilidad(con_error)
        self.assertEqual(self.s.disponibilidad(), base)

    def test_reiniciar_restaura_la_demostracion(self):
        self.nueva()
        self.s.reiniciar()
        self.assertEqual(len(self.s.actividades()), 5)


class TestContratoMemoria(ContratoFuenteDeDatos, unittest.TestCase):
    def crear(self):
        return SesionDemo(hoy=HOY)


class TestContratoSQLite(ContratoFuenteDeDatos, unittest.TestCase):
    def crear(self):
        repo = Repositorio(":memory:")
        self.addCleanup(repo.cerrar)
        return SesionSQLite(repo, "sid-prueba", nueva=True, hoy=HOY)
