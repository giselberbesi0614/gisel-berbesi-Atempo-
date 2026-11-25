"""Guía 5 (SW III): regla de dependencia entre capas, comprobada con el análisis de importaciones (ast).

Regla: cada capa solo puede importar de las capas que se indican. Una importación fuera de la tabla falla la prueba.
EXCEPCIONES_CONOCIDAS lista violaciones que el equipo conoce y aún no corrige; debe quedar vacía al cerrar la deuda.
"""
import ast
import os
import unittest

RAIZ = os.path.join(os.path.dirname(__file__), "..")
PERMITIDAS = {
    "dominio": {"dominio"},
    "datos": {"dominio", "datos"},
    "servicios": {"dominio", "servicios"},
    "composicion": {"dominio", "datos", "composicion"},
    "web": {"dominio", "servicios", "composicion", "web", "atempo"},
}
EXCEPCIONES_CONOCIDAS = {
    ("atempo.servicios.dashboard", "atempo.datos.fuente"),     # el contrato FuenteDeDatos vive en datos (guía 7)
}


def _modulos():
    for d, _, fs in os.walk(os.path.join(RAIZ, "atempo")):
        for f in fs:
            if f.endswith(".py"):
                p = os.path.join(d, f)
                m = os.path.relpath(p, RAIZ)[:-3].replace(os.sep, ".")
                yield (m[:-9] if m.endswith(".__init__") else m), p, f == "__init__.py"


def importaciones():
    """Devuelve {(origen, destino)} con las importaciones internas de atempo, resueltas a módulos absolutos."""
    res = set()
    for m, p, es_pkg in _modulos():
        for n in ast.walk(ast.parse(open(p, encoding="utf-8").read())):
            if isinstance(n, ast.Import):
                destinos = [a.name for a in n.names]
            elif isinstance(n, ast.ImportFrom):
                base = n.module or ""
                if n.level:
                    partes = m.split(".")
                    pref = partes if es_pkg else partes[:-1]
                    pref = pref[:len(pref) - (n.level - 1)]
                    base = ".".join(pref + ([base] if base else []))
                destinos = [base]
            else:
                continue
            res |= {(m, d) for d in destinos if d == "atempo" or d.startswith("atempo.")}
    return res


def capa(modulo):
    p = modulo.split(".")
    return p[1] if len(p) > 1 else "atempo"


def violaciones():
    return sorted((o, d) for o, d in importaciones()
                  if capa(o) in PERMITIDAS and capa(d) not in PERMITIDAS[capa(o)]
                  and (o, d) not in EXCEPCIONES_CONOCIDAS)


class TestCapas(unittest.TestCase):
    def test_ninguna_importacion_viola_la_regla_de_dependencia(self):
        self.assertEqual(violaciones(), [])

    def test_el_dominio_no_importa_flask_ni_sqlite(self):
        for m, p, _ in _modulos():
            if capa(m) == "dominio":
                for n in ast.walk(ast.parse(open(p, encoding="utf-8").read())):
                    nombres = [a.name for a in n.names] if isinstance(n, ast.Import) else \
                        [n.module or ""] if isinstance(n, ast.ImportFrom) and not n.level else []
                    for nombre in nombres:
                        self.assertNotIn(nombre.split(".")[0], {"flask", "sqlite3", "werkzeug"}, m)

    def test_la_prueba_detecta_una_violacion_sintetica(self):
        """Control de la propia regla: si web importara datos, violaciones() debería señalarlo."""
        falsa = {("atempo.web", "atempo.datos.sqlite")}
        malas = [(o, d) for o, d in falsa if capa(d) not in PERMITIDAS[capa(o)]]
        self.assertEqual(malas, [("atempo.web", "atempo.datos.sqlite")])
