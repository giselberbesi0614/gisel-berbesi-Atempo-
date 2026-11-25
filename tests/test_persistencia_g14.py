"""Guía 14 (SW III): atomicidad, repetición y permanencia tras reinicio sobre SQLite, con estado inicial y final."""
import logging
import os
import tempfile
import unittest

from atempo.datos.sqlite import VERSION_ESQUEMA, Repositorio
from atempo.dominio.errores import DatosNoDisponibles
from atempo.web import crear_app

DIAS = ("Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo")
ACT = {"nombre": "Informe", "fecha_limite": "2026-11-30", "horas_estimadas": 2}


class TestPersistencia(unittest.TestCase):
    def setUp(self):
        logging.disable(logging.CRITICAL)
        self.addCleanup(logging.disable, logging.NOTSET)
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.ruta = os.path.join(self.dir.name, "atempo.db")

    def abrir(self):
        r = Repositorio(self.ruta)
        self.addCleanup(lambda: r.con.close() if _abierta(r) else None)
        return r

    def test_atomicidad_siete_escrituras_de_disponibilidad_fallan_a_la_quinta(self):
        r = self.abrir()
        sid, s = r.obtener(None)
        inicial = s.disponibilidad()
        r.con.execute("CREATE TRIGGER corta BEFORE INSERT ON disponibilidad WHEN NEW.dia = 'Viernes' "
                      "BEGIN SELECT RAISE(ABORT, 'fallo entre escrituras'); END")
        with self.assertRaises(DatosNoDisponibles):
            s.guardar_disponibilidad({d: 1 for d in DIAS})          # escribe Lunes..Jueves y falla en Viernes
        r.con.execute("DROP TRIGGER corta")
        self.assertEqual(s.disponibilidad(), inicial)               # estado final == inicial: no quedó nada a medias

    def test_repeticion_completar_dos_veces_deja_el_mismo_estado_final(self):
        r = self.abrir()
        sid, s = r.obtener(None)
        aid = s.actividades()[0].id
        s.cambiar_estado(aid, True)
        una = r.con.execute("SELECT completada FROM actividad WHERE id=?", (aid,)).fetchone()[0]
        s.cambiar_estado(aid, True)
        dos = r.con.execute("SELECT completada FROM actividad WHERE id=?", (aid,)).fetchone()[0]
        self.assertEqual((una, dos), (1, 1))
        self.assertEqual(r.con.execute("SELECT count(*) FROM actividad WHERE id=?", (aid,)).fetchone()[0], 1)

    def test_repeticion_de_crear_NO_es_idempotente_hoy(self):
        """Limitación conocida (roadmap hito 3: idempotencia): dos POST iguales crean dos actividades."""
        r = self.abrir()
        c = crear_app(r).test_client()
        c.get("/api/v1/estado")
        n0 = len(c.get("/api/v1/estado").get_json()["actividades"])
        datos = {**ACT, "materia_id": c.get("/api/v1/estado").get_json()["materias"][0]["id"]}
        c.post("/api/v1/actividades", json=datos)
        c.post("/api/v1/actividades", json=datos)
        self.assertEqual(len(c.get("/api/v1/estado").get_json()["actividades"]), n0 + 2)

    def test_permanencia_el_estado_confirmado_se_lee_tras_cerrar_y_reabrir(self):
        r1 = self.abrir()
        sid, s = r1.obtener(None)
        aid = s.actividades()[0].id
        s.cambiar_estado(aid, True)
        r1.cerrar()                                                  # «reinicio» del servidor
        r2 = self.abrir()
        sid2, s2 = r2.obtener(sid)
        self.assertEqual(sid2, sid)
        self.assertTrue(next(a for a in s2.actividades() if a.id == aid).completada)
        self.assertEqual(r2.version(), VERSION_ESQUEMA)              # reabrir no re-ejecuta ni altera la migración

    def test_migracion_base_vacia_llega_a_la_version_actual_con_sus_tablas(self):
        r = self.abrir()
        tablas = {f[0] for f in r.con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        self.assertTrue({"sesion", "materia", "actividad", "disponibilidad"} <= tablas)
        self.assertEqual(r.version(), VERSION_ESQUEMA)


def _abierta(r):
    try:
        r.con.execute("SELECT 1")
        return True
    except Exception:
        return False
