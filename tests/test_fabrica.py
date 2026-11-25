"""Guía 9 (SW III): la regla de construcción se prueba sin sesión, sin Flask y sin base de datos (SRP)."""
import os
import subprocess
import sys
import unittest
from datetime import date

from atempo.dominio.errores import ActividadIncompleta, ErrorDeDominio, HorasInvalidas
from atempo.dominio.fabrica import fabricar_actividad

OK = {"nombre": "  Taller ", "fecha_limite": "2026-11-20", "horas_estimadas": 2, "materia_id": 1}
EXISTE = {1, 2}.__contains__
RAIZ = os.path.join(os.path.dirname(__file__), "..")


class TestFabrica(unittest.TestCase):
    def test_construye_y_normaliza(self):
        a = fabricar_actividad(OK, 7, False, EXISTE)
        self.assertEqual((a.id, a.nombre, a.fecha_limite, a.horas_estimadas, a.completada, a.materia_id),
                         (7, "Taller", date(2026, 11, 20), 2, False, 1))

    def test_conserva_el_estado_previo(self):
        self.assertTrue(fabricar_actividad(OK, 7, True, EXISTE).completada)

    def test_rechazos_con_el_error_correcto(self):
        casos = [({**OK, "materia_id": 9}, ErrorDeDominio), ({**OK, "materia_id": [1]}, ErrorDeDominio),
                 ({**OK, "materia_id": None}, ActividadIncompleta), ({**OK, "nombre": " "}, ActividadIncompleta),
                 ({**OK, "fecha_limite": "20/11"}, ActividadIncompleta), ({**OK, "horas_estimadas": 0}, HorasInvalidas),
                 ({**OK, "horas_estimadas": None}, ActividadIncompleta)]
        for datos, error in casos:
            with self.assertRaises(error, msg=datos):
                fabricar_actividad(datos, 1, False, EXISTE)

    def test_no_toca_flask_ni_sqlite(self):
        """En un proceso nuevo: importar la fábrica no carga Flask ni sqlite3."""
        codigo = ("import sys, atempo.dominio.fabrica; "
                  "sys.exit(1 if {'flask', 'sqlite3'} & set(sys.modules) else 0)")
        self.assertEqual(subprocess.run([sys.executable, "-c", codigo], cwd=RAIZ).returncode, 0)
