# Matriz de trazabilidad (línea base de diseño, versión 1.0 del 24 de noviembre de 2026)

Código de partida `c54780a`; ramas de trabajo en `sw3/entrega`.

| Requisito | Regla | Diseño o contrato | Prueba |
|---|---|---|---|
| RF-02 Registrar actividad (CA-03, CA-04) | RN-01 | UC-02; `servicios/actividades.py`; `dominio/fabrica.py`; `docs/contratos/registrar_actividad.md` | `tests/test_servicio_actividades.py`, `tests/test_fabrica.py`, `tests/test_contrato_fuente.py` |
| RF-03 Nivel de carga (CA-07 a CA-10) | RN-03 | `CalculadoraDeCarga` con `PoliticaDeClasificacion` | `tests/test_caracterizacion_clasificacion.py`, `tests/test_politicas.py`, `tests/test_criterios_erc.py` |
| RF-07 Completar actividad (CA-11) | RN-04, T-02, T-09 | `Actividad.marcar_completada()` | `tests/test_estados_actividad.py`, `tests/test_robustez.py` |
| RF-06 Recomendaciones (CA-14) | RN-05 | `priorizador` con `ES_URGENTE` | `tests/test_especificaciones.py`, `tests/test_resumen_equivalencia.py` |
| RNF-05 Mantenibilidad | — | Regla de dependencia entre capas | `tests/test_capas.py` |
| RNF-01 Rendimiento | — | ADR-14: p95 ≤ 500 ms | `docs/sw3/evidencia/g15_carga_*.txt` (local) |
