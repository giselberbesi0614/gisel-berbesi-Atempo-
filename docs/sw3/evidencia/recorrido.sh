#!/bin/bash
# Recorrido mínimo repetible del MVP: salud, estado, crear actividad, completarla, rechazo por RN-02
B=${1:-http://127.0.0.1:8765}; J=/tmp/g1/cj.txt; rm -f $J
echo "# commit: $(git -C /home/claude/atempo_sw3 rev-parse --short HEAD)"
echo "\$ curl $B/salud";                   curl -s -w ' [HTTP %{http_code}]\n' $B/salud
echo "\$ GET /api/v1/estado";              curl -s -c $J -b $J -w ' [HTTP %{http_code}]\n' $B/api/v1/estado | python3 -c "import sys,json;t=sys.stdin.read();d,c=t.rsplit(' [HTTP',1);j=json.loads(d);print(' carga:',j['resumen']['carga']['mensaje'],'| actividades:',len(j['actividades']),'| HTTP'+c.strip())"
echo "\$ POST /api/v1/actividades (válida)"; curl -s -c $J -b $J -X POST -H 'Content-Type: application/json' -d '{"nombre":"Taller SW III","fecha_limite":"2026-11-30","horas_estimadas":3,"materia_id":2}' -w ' [HTTP %{http_code}]\n' $B/api/v1/actividades | python3 -c "import sys,json;t=sys.stdin.read();d,c=t.rsplit(' [HTTP',1);j=json.loads(d);print(' actividades:',len(j['actividades']),'| carga:',j['resumen']['carga']['mensaje'],'| HTTP'+c.strip())"
echo "\$ POST /api/v1/actividades (horas 0 -> rechazo)"; curl -s -c $J -b $J -X POST -H 'Content-Type: application/json' -d '{"nombre":"X","fecha_limite":"2026-11-30","horas_estimadas":0,"materia_id":2}' -w ' [HTTP %{http_code}]\n' $B/api/v1/actividades
echo "\$ PUT /api/v1/disponibilidad (Lunes 30 -> rechazo)"; curl -s -c $J -b $J -X PUT -H 'Content-Type: application/json' -d '{"Lunes":30}' -w ' [HTTP %{http_code}]\n' $B/api/v1/disponibilidad
