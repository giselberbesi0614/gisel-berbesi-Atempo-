"""Pruebas de caracterización de la clasificación RN-03 (guía 3 de SW III).

Se escribieron ANTES de introducir Strategy: capturan lo que hacía el código con las umbrales fijos 50 y 80.
El archivo golden_clasificacion.json se generó con el commit anterior al refactor (ver historial de git).
"""
import json
import os
import unittest
from datetime import date

from atempo.dominio.calculadora import CalculadoraDeCarga
from atempo.dominio.modelos import Actividad, Nivel

GOLDEN = os.path.join(os.path.dirname(__file__), "golden_clasificacion.json")


class TestCaracterizacionClasificacion(unittest.TestCase):
    def test_malla_de_porcentajes_igual_al_comportamiento_previo(self):
        """481 porcentajes (0,00 a 120,00 en pasos de 0,25): nivel y entero mostrado no cambian."""
        from atempo.dominio.calculadora import porcentaje_para_mostrar
        esperado = json.load(open(GOLDEN, encoding="utf-8"))
        self.assertEqual(len(esperado), 481)
        for clave, (nivel, mostrado) in esperado.items():
            p = float(clave)
            n = CalculadoraDeCarga._clasificar(p)
            self.assertEqual((n.value, porcentaje_para_mostrar(n, p)), (nivel, mostrado), clave)

    def test_def05_16_1_de_20_es_alta_y_se_muestra_81(self):
        """PA-13 / DEF-05: 16,1 h de 20 h = 80,5 % es Alta y el entero mostrado no es 80."""
        a = [Actividad(1, "A", date(2026, 11, 10), 16.1, False, 1)]
        r = CalculadoraDeCarga().calcular(a, 20)
        self.assertEqual(r.nivel, Nivel.ALTA)
        from atempo.dominio.calculadora import porcentaje_para_mostrar
        self.assertEqual(porcentaje_para_mostrar(r.nivel, r.porcentaje), 81)
