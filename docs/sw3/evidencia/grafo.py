"""Mapa de importaciones internas de atempo (por módulo y por capa). Uso: python grafo.py [raiz]"""
import ast, os, sys
raiz = sys.argv[1] if len(sys.argv) > 1 else "."
pkg = os.path.join(raiz, "atempo")
mods = {}
for d, _, fs in os.walk(pkg):
    for f in fs:
        if f.endswith(".py"):
            p = os.path.join(d, f); m = os.path.relpath(p, raiz)[:-3].replace(os.sep, ".")
            mods[m[:-9] if m.endswith(".__init__") else m] = p
def resolver(m, nodo):
    if isinstance(nodo, ast.Import): return [a.name for a in nodo.names]
    base = nodo.module or ""
    if nodo.level:
        partes = m.split(".")
        # paquete del módulo: __init__ ya se recortó; si es módulo normal, quitar el último
        es_pkg = os.path.basename(mods[m]) == "__init__.py"
        pref = partes if es_pkg else partes[:-1]
        pref = pref[: len(pref) - (nodo.level - 1)]
        base = ".".join(pref + ([base] if base else []))
    return [base]
aristas = set()
for m, p in mods.items():
    for n in ast.walk(ast.parse(open(p, encoding="utf-8").read())):
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            for t in resolver(m, n):
                if t.startswith("atempo"):
                    aristas.add((m, t))
def capa(m):
    p = m.split(".")
    return p[1] if len(p) > 1 else "atempo"
print("== módulo -> módulo")
for a, b in sorted(aristas): print(f"{a} -> {b}")
print("== capa -> capa")
for a, b in sorted({(capa(a), capa(b)) for a, b in aristas if capa(a) != capa(b)}): print(f"{a} -> {b}")
# ciclos entre módulos
g = {}
for a, b in aristas: g.setdefault(a, set()).add(b)
def ciclos():
    res = []
    def dfs(n, ruta):
        for v in g.get(n, ()):
            if v in ruta: res.append(ruta[ruta.index(v):] + [v])
            elif v in g or v in mods: dfs(v, ruta + [v])
    for n in list(g): dfs(n, [n])
    return {tuple(c) for c in res}
c = ciclos()
print("== ciclos:", "ninguno" if not c else c)
