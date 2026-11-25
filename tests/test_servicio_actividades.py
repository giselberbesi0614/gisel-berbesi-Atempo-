"""Guía 6 (SW III): contrato de registrar_actividad con tres caminos sobre las dos implementaciones de datos.

Éxito -> 201 y dato persistido; rechazo por regla -> 400 y nada persistido; fuente caída -> 503 técnico.
"""
import logging
import os
import tempfile
import unittest
from datetime import date

from atempo.datos.sesiones import GestorDeSesiones
from atempo.datos.sqlite import Repositorio
from atempo.dominio.errores import DatosNoDisponibles, ErrorDeDominio
from atempo.servicios.actividades import ActividadRegistrada, registrar_actividad
from atempo.web import crear_app

OK = {"nombre": "Taller SW III", "fecha_limite": "2026-11-30", "horas_estimadas": 3, "materia_id": 2}


class _Contrato:
    """Mismas expectativas para memoria y SQLite (contrato compartido)."""

    def crear_gestor(self):
        raise NotImplementedError

    def romper_dependencia(self):
        raise NotImplementedError

    def setUp(self):
        logging.disable(logging.CRITICAL)
        self.addCleanup(logging.disable, logging.NOTSET)
        self.gestor = self.crear_gestor()
        self.c = crear_app(self.gestor).test_client()
        self.c.get("/api/v1/estado")                       # crea la sesión (cookie)

    def pendientes(self):
        return len(self.c.get("/api/v1/estado").get_json()["actividades"])

    def test_exito_201_y_persiste(self):
        antes = self.pendientes()
        r = self.c.post("/api/v1/actividades", json=OK)
        self.assertEqual(r.status_code, 201)
        self.assertEqual(self.pendientes(), antes + 1)
        self.assertIn("Taller SW III", [a["nombre"] for a in r.get_json()["actividades"]])

    def test_rechazo_por_regla_400_y_no_persiste(self):
        antes = self.pendientes()
        for malo in ({**OK, "horas_estimadas": 0}, {**OK, "nombre": "  "}, {**OK, "fecha_limite": "30/11"},
                     {**OK, "materia_id": 999}):
            r = self.c.post("/api/v1/actividades", json=malo)
            self.assertEqual(r.status_code, 400, malo)
            self.assertNotIn("codigo", r.get_json())        # un rechazo de negocio no se disfraza de error técnico
        self.assertEqual(self.pendientes(), antes)

    def test_dependencia_caida_503_tecnico_sin_detalles(self):
        self.romper_dependencia()
        r = self.c.post("/api/v1/actividades", json=OK)
        self.assertEqual(r.status_code, 503)
        self.assertEqual(r.get_json()["codigo"], "DATOS_NO_DISPONIBLES")
        texto = r.get_data(as_text=True).lower()
        for fuga in ("sqlite", "closed", "traceback", "operationalerror"):
            self.assertNotIn(fuga, texto)

    def test_el_servicio_devuelve_un_dto_no_la_entidad(self):
        s = self.gestor.obtener(None)[1]
        d = registrar_actividad(s, {**OK, "materia_id": s.materias()[0].id})
        self.assertIsInstance(d, ActividadRegistrada)
        self.assertEqual((d.nombre, d.estado, d.fecha_limite), ("Taller SW III", "pendiente", "2026-11-30"))
        with self.assertRaises(ErrorDeDominio):
            registrar_actividad(s, {**OK, "materia_id": s.materias()[0].id, "horas_estimadas": -1})


class TestContratoSQLite(_Contrato, unittest.TestCase):
    def crear_gestor(self):
        r = Repositorio(":memory:")
        self.addCleanup(lambda: r.con.close() if self._abierta(r) else None)
        return r

    @staticmethod
    def _abierta(r):
        try:
            r.con.execute("SELECT 1")
            return True
        except Exception:
            return False

    def romper_dependencia(self):
        self.gestor.cerrar()                               # la base deja de estar disponible

    def test_salud_tambien_informa_503(self):
        self.romper_dependencia()
        self.assertEqual(self.c.get("/salud").status_code, 503)


class TestContratoMemoria(_Contrato, unittest.TestCase):
    def crear_gestor(self):
        return GestorDeSesiones()

    def romper_dependencia(self):
        raise unittest.SkipTest("La memoria del proceso no tiene una dependencia externa que pueda fallar.")


class TestFalloSimuladoEnMedioDeLaEscritura(unittest.TestCase):
    def test_sin_error_tecnico_se_confirma_y_con_error_no_queda_nada(self):
        logging.disable(logging.CRITICAL)
        self.addCleanup(logging.disable, logging.NOTSET)
        with tempfile.TemporaryDirectory() as d:
            repo = Repositorio(os.path.join(d, "a.db"))
            sid, s = repo.obtener(None)
            antes = len(s.actividades())
            repo.con.execute("PRAGMA query_only = ON")        # la escritura falla con sqlite3.OperationalError
            with self.assertRaises(DatosNoDisponibles):
                registrar_actividad(s, OK)
            repo.con.execute("PRAGMA query_only = OFF")
            self.assertEqual(len(s.actividades()), antes)
            repo.cerrar()
