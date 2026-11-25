"""Prueba de carga local (guía 15): N sesiones virtuales durante T segundos contra Atempo en localhost.
Cada sesión tiene su cookie y repite: GET /api/v1/estado, PATCH completada, GET /salud. Mide latencia por petición."""
import http.client, json, sys, threading, time, statistics
N, T, PUERTO = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3])
lat, err, tot = [], [0], [0]; lock = threading.Lock()
def sesion(i):
    ids = []
    c = http.client.HTTPConnection("127.0.0.1", PUERTO, timeout=10); cookie = None; fin = time.time() + T; k = 0
    def pedir(m, u, cuerpo=None):
        nonlocal cookie
        h = {"Content-Type": "application/json"}
        if cookie: h["Cookie"] = cookie
        t0 = time.perf_counter()
        try:
            c.request(m, u, json.dumps(cuerpo) if cuerpo is not None else None, h); r = c.getresponse(); cuerpo_r = r.read()
            if m == "GET" and u.endswith("/estado") and not ids:
                ids.extend(a["id"] for a in json.loads(cuerpo_r)["actividades"])
            ms = (time.perf_counter() - t0) * 1000
            sc = r.getheader("Set-Cookie")
            if sc and not cookie: cookie = sc.split(";")[0]
            with lock:
                lat.append(ms); tot[0] += 1
                if r.status >= 400: err[0] += 1
        except Exception:
            with lock: err[0] += 1; tot[0] += 1
    while time.time() < fin:
        pedir("GET", "/api/v1/estado"); pedir("PATCH", "/api/v1/actividades/%d/completada" % ids[k % len(ids)], {"completada": k % 2 == 0}); pedir("GET", "/salud"); k += 1
        time.sleep(0.05)
hs = [threading.Thread(target=sesion, args=(i,)) for i in range(N)]
t0 = time.time(); [h.start() for h in hs]; [h.join() for h in hs]; dur = time.time() - t0
lat.sort(); q = lambda p: lat[min(len(lat) - 1, int(len(lat) * p))]
print(json.dumps({"sesiones": N, "duracion_s": round(dur, 1), "peticiones": tot[0], "errores": err[0],
  "p50_ms": round(q(.5), 1), "p95_ms": round(q(.95), 1), "max_ms": round(lat[-1], 1), "rps": round(tot[0] / dur, 1)}, ensure_ascii=False))
