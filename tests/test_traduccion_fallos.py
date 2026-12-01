"""Guía 6 (SW III): qué errores de SQLite se traducen a 'datos no disponibles' y cuáles no.

InterfaceError es un defecto de programación (parámetro mal tipado), no una caída de la base:
no debe disfrazarse de 503 «intenta de nuevo».
"""
import logging
import sqlite3
import unittest

from atempo.datos.sqlite import _traducir_fallos
from atempo.dominio.errores import DatosNoDisponibles


def _lanzando(exc):
    @_traducir_fallos
    def operacion():
        raise exc
    return operacion


class TraduccionDeFallos(unittest.TestCase):
    def setUp(self):
        logging.disable(logging.CRITICAL)
        self.addCleanup(logging.disable, logging.NOTSET)

    def test_operational_error_se_traduce_a_datos_no_disponibles(self):
        with self.assertRaises(DatosNoDisponibles):
            _lanzando(sqlite3.OperationalError("unable to open database file"))()

    def test_database_error_se_traduce_a_datos_no_disponibles(self):
        with self.assertRaises(DatosNoDisponibles):
            _lanzando(sqlite3.DatabaseError("file is not a database"))()

    def test_interface_error_no_se_disfraza_de_503(self):
        with self.assertRaises(sqlite3.InterfaceError):
            _lanzando(sqlite3.InterfaceError("tipo no soportado"))()

    def test_sin_error_devuelve_el_resultado(self):
        @_traducir_fallos
        def operacion():
            return 7
        self.assertEqual(operacion(), 7)


if __name__ == "__main__":
    unittest.main()
