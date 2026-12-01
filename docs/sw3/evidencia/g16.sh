#!/bin/bash
# Procedimiento reproducible local (guía 16): arranque, salud, operación nominal, respaldo, daño, restauración, reversión.
set -u; cd /home/claude/atempo_sw3; D=/tmp/g16; rm -rf $D; mkdir -p $D; P=8768
ms() { echo $(( ($(date +%s%N) - $1) / 1000000 )); }
arrancar() { (ATEMPO_DB=$D/atempo.db ATEMPO_PORT=$P python3 -c "
import logging,os; logging.disable(logging.CRITICAL)
import sys; sys.path.insert(0, '${1:-.}')
from atempo.web import crear_app
crear_app().run(port=int(os.environ['ATEMPO_PORT']), threaded=True)" >$D/srv.log 2>&1 & echo $! > $D/pid); }
esperar() { for i in $(seq 1 100); do curl -fsS --max-time 1 127.0.0.1:$P/salud >/dev/null 2>&1 && return 0; sleep 0.05; done; return 1; }
echo "commit: $(git rev-parse --short HEAD) | $(python3 --version) | Flask $(python3 -c 'import flask;print(flask.__version__)')"
T=$(date +%s%N); arrancar; esperar; echo "1) arranque -> /salud responde en $(ms $T) ms: $(curl -s 127.0.0.1:$P/salud)"
T=$(date +%s%N); J=$D/cj; curl -s -c $J -b $J 127.0.0.1:$P/api/v1/estado >/dev/null
R=$(curl -s -c $J -b $J -X POST -H 'Content-Type: application/json' -d '{"nombre":"Prueba G16","fecha_limite":"2026-11-30","horas_estimadas":2,"materia_id":2}' -o /dev/null -w '%{http_code}' 127.0.0.1:$P/api/v1/actividades)
echo "2) operación nominal: POST /actividades -> HTTP $R en $(ms $T) ms"
N=$(curl -s -b $J 127.0.0.1:$P/api/v1/estado | python3 -c "import sys,json;print(len(json.load(sys.stdin)['actividades']))"); echo "   actividades de la sesión: $N"
T=$(date +%s%N); python3 scripts/respaldar.py $D/atempo.db $D/respaldo.db; echo "3) respaldo en $(ms $T) ms"
kill $(cat $D/pid); sleep 0.3; head -c 200 /dev/urandom > $D/atempo.db; echo "4) base dañada a propósito (200 bytes aleatorios)"
arrancar; sleep 1; echo "   arranque con base dañada -> $(curl -s -o /dev/null -w 'HTTP %{http_code}' --max-time 2 127.0.0.1:$P/salud 2>&1)"; tail -1 $D/srv.log; kill $(cat $D/pid) 2>/dev/null
T=$(date +%s%N); cp $D/respaldo.db $D/atempo.db; arrancar; esperar; echo "5) restauración desde respaldo + arranque: /salud en $(ms $T) ms: $(curl -s 127.0.0.1:$P/salud)"
echo "   sesión anterior conserva la actividad: $(curl -s -b $J 127.0.0.1:$P/api/v1/estado | python3 -c "import sys,json;print(any(a['nombre']=='Prueba G16' for a in json.load(sys.stdin)['actividades']))")"
kill $(cat $D/pid); sleep 0.3
git worktree add -q $D/anterior c54780a 2>/dev/null
T=$(date +%s%N); arrancar $D/anterior; esperar; echo "6) reversión de código a c54780a (v0.3.0 +1): /salud en $(ms $T) ms: $(curl -s 127.0.0.1:$P/salud)"
echo "   la base (esquema v1) sigue siendo compatible: $(curl -s -b $J 127.0.0.1:$P/api/v1/estado | python3 -c "import sys,json;print(len(json.load(sys.stdin)['actividades']),'actividades')")"
kill $(cat $D/pid); git worktree remove --force $D/anterior
