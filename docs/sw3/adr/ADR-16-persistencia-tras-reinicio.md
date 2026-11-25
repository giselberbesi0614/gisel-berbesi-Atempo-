# ADR-16 · Persistencia de datos tras reinicio del alojamiento

- **Estado:** Propuesta, redactada con asistencia de IA el 24 de noviembre de 2026. La autora decide si la acepta.
- **Requisitos vinculados:** RNF-06 (costo), RNF-07 (disponibilidad), RNF-03 / RN-06 (solo datos de demostración), ESC-09 (disco efímero, SW II).
- **Línea base:** commit `c54780a`, esquema SQLite v1.

## Contexto
En Render (plan gratuito) el disco es efímero: el 7 de noviembre de 2026 una actividad creada a las 10:25 p. m. ya no estaba hacia las 11:59 p. m. (6 → 5 actividades, ESC-09). Atempo solo guarda datos de demostración y no promete disponibilidad.

## Alternativas
| | A. Mantener SQLite en disco efímero | B. SQLite en disco persistente de Render | C. Base gestionada (Render Postgres) |
|---|---|---|---|
| Costo (verificado el 24-nov-2026 en render.com/pricing) | 0 USD | Instancia Starter 7 USD/mes + disco 0,25 USD/GB/mes (1 GB: 7,25 USD/mes) | Precio no consultado |
| Cambios de código | Ninguno | Ninguno (apunta `ATEMPO_DB` al disco montado) | Nuevo adaptador de `FuenteDeDatos`; hay que pasar las mismas pruebas de contrato |
| Datos tras un reinicio | Se pierden (observado) | Se conservan | Se conservan |
| Riesgo | Pérdida visible para quien pruebe | Costo; el plan gratuito no admite disco | Costo y complejidad desproporcionados para datos ficticios |

## Decisión propuesta
Mantener **A** mientras todos los datos sean de demostración. Evidencia: RNF-06 exige costo cero y RN-06 prohíbe datos reales.

## Condiciones para reconsiderarla
1. Aparece un dato que no sea de demostración (cuentas, consentimiento: DP-07 y DP-08).
2. Un piloto exige conservar datos más de un día.
3. Se necesita un RPO menor que «hasta el próximo reinicio».
Entonces se evalúa B primero, porque no exige tocar código.

## Consecuencias
Se acepta que los datos se pierdan al reiniciar. Debe comunicarse en la interfaz y en el README. El respaldo manual (`scripts/respaldar.py`) cubre solo una base con disco persistente. Está pendiente medir el RPO real de B.
