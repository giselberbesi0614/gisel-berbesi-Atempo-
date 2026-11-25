# ADR-17 · Domain Model frente a Transaction Script para el registro de actividades

- **Estado:** Propuesta, redactada con asistencia de IA el 24 de noviembre de 2026.
- **Evidencia:** `experimentos/g12/` (commits `22ec557` y `5c90fbb`), `tests/test_experimento_g12.py`, `docs/sw3/evidencia/g12_costo_cambio.txt`.

## Contexto
El flujo registrar, editar e importar actividades comparte las mismas reglas (RN-01 y la referencia a la materia). Se implementó dos veces con las mismas pruebas y se introdujo un cambio hipotético: «una actividad no puede estimar más de 24 horas».

## Observaciones
| Criterio | Transaction Script | Domain Model |
|---|---|---|
| Líneas del módulo | 85 | 66 |
| Lugares donde está la regla «horas > 0» | 3 (una por operación) | 1 (la entidad) |
| Lugares que cambiaron con el tope de 24 h | 3 (+6 líneas) | 1 (+2 líneas) |
| Casos equivalentes que pasan | 4 de 4 | 4 de 4 |

Nota metodológica: la versión TS se escribió en el estilo habitual de ese patrón (reglas en línea). La duplicación es consecuencia de ese estilo y no una medición externa.

## Decisión propuesta
Mantener **Domain Model** (entidad `Actividad` y `fabricar_actividad`), porque tres operaciones comparten las mismas invariantes y el cambio costó un tercio de ediciones.

## Condición para reconsiderarla
Un flujo de una sola operación, sin invariantes compartidas y de baja variación puede quedarse como script. Se reconsidera si el dominio dejara de tener reglas propias (solo CRUD).

## Límite
Esfuerzo medido en líneas y lugares editados, no en horas. Dos versiones de un mismo equipo no permiten generalizar.
