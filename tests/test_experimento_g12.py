"""Guía 12 (SW III): los MISMOS tres casos sobre Transaction Script y Domain Model, con resultados idénticos."""
import unittest
from datetime import date

from atempo.dominio.errores import ActividadIncompleta, ErrorDeDominio, HorasInvalidas
from experimentos.g12 import domain_model as dm
from experimentos.g12 import transaction_script as ts
from experimentos.g12.almacen import Almacen

OK = {"nombre": "  Taller ", "fecha_limite": "2026-11-20", "horas_estimadas": 2, "materia_id": 1}


def visible(f):
    """Forma común observable: (nombre, fecha, horas, materia)."""
    if isinstance(f, dict):
        return (f["nombre"], f["fecha"], f["horas"], f["materia"])
    return (f.nombre, f.fecha_limite, float(f.horas_estimadas), f.materia_id)


class _Casos:
    impl = None

    def setUp(self):
        self.a = Almacen()

    def test_caso1_registro_valido(self):
        self.impl.registrar(self.a, OK)
        self.assertEqual([visible(f) for f in self.a.listar()], [("Taller", date(2026, 11, 20), 2.0, 1)])

    def test_caso2_horas_cero_se_rechaza_y_no_guarda(self):
        with self.assertRaises(HorasInvalidas):
            self.impl.registrar(self.a, {**OK, "horas_estimadas": 0})
        self.assertEqual(self.a.listar(), [])

    def test_caso3_edicion_y_rechazo_por_materia_inexistente(self):
        i = self.impl.registrar(self.a, OK)
        self.impl.editar(self.a, i, {**OK, "nombre": "Otro", "horas_estimadas": 5})
        self.assertEqual(visible(self.a.listar()[0])[0::2], ("Otro", 5.0))
        antes = [visible(f) for f in self.a.listar()]
        with self.assertRaises(ErrorDeDominio):
            self.impl.editar(self.a, i, {**OK, "materia_id": 99})
        self.assertEqual([visible(f) for f in self.a.listar()], antes)

    def test_cambio_de_regla_tope_de_24_horas_en_las_tres_operaciones(self):
        """CR hipotético de la guía 12: 24 se acepta, 24,5 se rechaza en registrar, editar e importar."""
        self.impl.registrar(self.a, {**OK, "horas_estimadas": 24})
        for f in (lambda: self.impl.registrar(self.a, {**OK, "horas_estimadas": 24.5}),
                  lambda: self.impl.editar(self.a, 1, {**OK, "horas_estimadas": 24.5}),
                  lambda: self.impl.importar_lote(self.a, [{**OK, "horas_estimadas": 24.5}])):
            with self.assertRaises(HorasInvalidas):
                f()
        self.assertEqual(len(self.a.listar()), 1)

    def test_lote_es_todo_o_nada(self):
        with self.assertRaises(ActividadIncompleta):
            self.impl.importar_lote(self.a, [OK, {**OK, "nombre": ""}])
        self.assertEqual(self.a.listar(), [])
        self.assertEqual(self.impl.importar_lote(self.a, [OK, OK]), 2)


class TestTransactionScript(_Casos, unittest.TestCase):
    impl = ts


class TestDomainModel(_Casos, unittest.TestCase):
    impl = dm
