"""Guía 13 (SW III): Specification para la regla de urgencia (RN-05) con frontera, combinación y dominio aislado."""
import os
import subprocess
import sys
import unittest
from datetime import date

from atempo.dominio.especificaciones import ContextoDeUrgencia as C
from atempo.dominio.especificaciones import NivelEs, VenceEnAlMas
from atempo.dominio.modelos import Actividad, Nivel
from atempo.dominio.priorizador import ES_URGENTE, recomendar

RAIZ = os.path.join(os.path.dirname(__file__), "..")


class TestEspecificaciones(unittest.TestCase):
    def test_frontera_3_dias_cumple_y_4_no_con_carga_alta(self):
        self.assertTrue(ES_URGENTE.es_satisfecha_por(C(Nivel.ALTA, 3)))
        self.assertFalse(ES_URGENTE.es_satisfecha_por(C(Nivel.ALTA, 4)))

    def test_tabla_de_verdad_de_la_conjuncion(self):
        for nivel, dias, esperado in ((Nivel.ALTA, 2, True), (Nivel.ALTA, 9, False),
                                      (Nivel.MEDIA, 2, False), (Nivel.MEDIA, 9, False), (None, 2, False)):
            self.assertEqual(ES_URGENTE.es_satisfecha_por(C(nivel, dias)), esperado, (nivel, dias))

    def test_disyuncion_cambia_la_semantica_resalta_vence_hoy_aunque_la_carga_no_sea_alta(self):
        regla_o = NivelEs(Nivel.ALTA) | VenceEnAlMas(0)
        self.assertFalse(ES_URGENTE.es_satisfecha_por(C(Nivel.BAJA, 0)))
        self.assertTrue(regla_o.es_satisfecha_por(C(Nivel.BAJA, 0)))
        self.assertTrue(regla_o.es_satisfecha_por(C(Nivel.ALTA, 30)))      # con O basta una condición
        self.assertFalse(regla_o.es_satisfecha_por(C(Nivel.MEDIA, 1)))

    def test_negacion_y_actividades_ya_vencidas(self):
        self.assertTrue((~NivelEs(Nivel.ALTA)).es_satisfecha_por(C(Nivel.BAJA, 1)))
        self.assertTrue(ES_URGENTE.es_satisfecha_por(C(Nivel.ALTA, -2)))   # comportamiento actual: vencidas se resaltan

    def test_el_priorizador_conserva_su_comportamiento(self):
        hoy = date(2026, 11, 10)
        acts = [Actividad(i, f"A{i}", date(2026, 11, d), 1, False, 1) for i, d in ((1, 12), (2, 13), (3, 14), (4, 20))]
        res = [(r.actividad.id, r.resaltada) for r in recomendar(acts, hoy, Nivel.ALTA)]
        self.assertEqual(res, [(1, True), (2, True), (3, False), (4, False)])
        self.assertFalse(any(r.resaltada for r in recomendar(acts, hoy, Nivel.MEDIA)))

    def test_el_dominio_se_ejecuta_sin_flask_ni_base_de_datos(self):
        codigo = ("import sys; import atempo.dominio.priorizador, atempo.dominio.calculadora; "
                  "sys.exit(1 if {'flask', 'sqlite3', 'werkzeug'} & set(sys.modules) else 0)")
        self.assertEqual(subprocess.run([sys.executable, "-c", codigo], cwd=RAIZ).returncode, 0)
