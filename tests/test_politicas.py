"""Guía 3 (SW III): una variante nueva y un adaptador de prueba se integran sin modificar al consumidor."""
import unittest
from datetime import date

from atempo.dominio.calculadora import CalculadoraDeCarga, porcentaje_para_mostrar
from atempo.dominio.modelos import Actividad, Nivel
from atempo.dominio.politicas import POLITICA_RN03, PoliticaPorUmbrales
from atempo.servicios.dashboard import Dashboard
from atempo.datos.sesiones import SesionDemo

F = date(2026, 11, 10)


class PoliticaBinaria:
    """Variante de demostración definida solo en la prueba: Baja si < 60 %, Alta en otro caso (sin Media)."""
    umbral_media = 60
    umbral_alta = 60

    def clasificar(self, porcentaje):
        return Nivel.BAJA if porcentaje < 60 else Nivel.ALTA


def adaptar_calendario_externo(evento: dict, materia_id: int, id: int) -> Actividad:
    """Adapter de prueba: traduce {'title','due','hours'} de un calendario externo al contrato interno Actividad."""
    return Actividad(id, evento["title"], date.fromisoformat(evento["due"][:10]), float(evento["hours"]),
                     False, materia_id)


class TestStrategy(unittest.TestCase):
    def test_politica_por_defecto_es_rn03(self):
        self.assertIs(CalculadoraDeCarga().politica, POLITICA_RN03)

    def test_variante_con_otros_umbrales_sin_tocar_la_calculadora(self):
        estricta = PoliticaPorUmbrales(40, 70)            # 45 % es Media aquí y Baja con RN-03
        a = [Actividad(1, "A", F, 9, False, 1)]
        self.assertEqual(CalculadoraDeCarga().calcular(a, 20).nivel, Nivel.BAJA)
        r = CalculadoraDeCarga(estricta).calcular(a, 20)
        self.assertEqual(r.nivel, Nivel.MEDIA)
        self.assertEqual(porcentaje_para_mostrar(r.nivel, r.porcentaje, estricta), 45)

    def test_entero_mostrado_coherente_con_la_variante(self):
        """Sin pasar la política, 45 % Media se mostraría como 50 (el mínimo de RN-03): contradice el cálculo."""
        estricta = PoliticaPorUmbrales(40, 70)
        self.assertEqual(porcentaje_para_mostrar(Nivel.MEDIA, 45.0), 50)          # comportamiento sin política
        self.assertEqual(porcentaje_para_mostrar(Nivel.MEDIA, 45.0, estricta), 45)

    def test_variante_nueva_binaria(self):
        a = [Actividad(1, "A", F, 13, False, 1)]
        self.assertEqual(CalculadoraDeCarga(PoliticaBinaria()).calcular(a, 20).nivel, Nivel.ALTA)

    def test_dashboard_usa_la_politica_de_su_calculadora(self):
        s = SesionDemo(hoy=date(2026, 11, 1))
        for x in list(s.actividades()):
            s.eliminar_actividad(x.id)
        s.guardar_disponibilidad({d: 20 / 7 for d in ("Lunes", "Martes", "Miércoles", "Jueves", "Viernes",
                                                       "Sábado", "Domingo")})
        s.guardar_actividad({"nombre": "A", "fecha_limite": "2026-11-10", "horas_estimadas": 9, "materia_id": 1})
        self.assertEqual(Dashboard(s).mostrar(), "Carga Baja (45%)")
        self.assertEqual(Dashboard(s, CalculadoraDeCarga(PoliticaPorUmbrales(40, 70))).mostrar(), "Carga Media (45%)")

    def test_umbrales_invalidos_rechazados(self):
        for m, a in ((0, 80), (80, 50), (50, 50)):
            with self.assertRaises(ValueError):
                PoliticaPorUmbrales(m, a)

    def test_adapter_de_prueba_conserva_el_contrato_interno(self):
        ev = {"title": "Parcial", "due": "2026-11-12T08:00:00", "hours": "6"}
        a = adaptar_calendario_externo(ev, 3, 77)
        self.assertEqual((a.nombre, a.fecha_limite, a.horas_estimadas, a.completada),
                         ("Parcial", date(2026, 11, 12), 6.0, False))
        r = CalculadoraDeCarga().calcular([a], 10)
        self.assertEqual(r.nivel, Nivel.MEDIA)           # 60 %
