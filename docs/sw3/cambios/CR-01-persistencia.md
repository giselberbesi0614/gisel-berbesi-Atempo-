# CR-01 · Conservar los datos tras reiniciar el alojamiento

- **Estado:** Propuesta, sin aprobar. Redactada con asistencia de IA el 24 de noviembre de 2026.
- **Línea base afectada:** v0.3.0 (`14aac22`); código de partida `c54780a`.
- **Origen:** ESC-09 (pérdida observada de datos) y roadmap hito 2 del Dossier («datos persistentes, respaldo»).
- **Aprobador propuesto:** docente de la asignatura (quien define el alcance). [PENDIENTE: confirmar quién aprueba]

## Análisis de impacto
| Elemento | Impacto |
|---|---|
| Requisitos | RNF-06 (costo cero) entra en conflicto con un disco persistente (7,25 USD/mes) |
| Diseño | Ninguno en código si se monta un disco; DDS §7.1 y §14 cambian |
| Pruebas | Nueva prueba de recuperación; `tests/test_persistencia_g14.py` ya cubre reinicio local |
| Operación | Runbook de base de datos pasa de «no probado» a «verificar en Render» |
| ADR | ADR-16 |

## Dos incrementos
1. **Incremento 1 (reversible, 0 USD):** aviso visible «los datos de demostración se reinician» y respaldo manual verificado. Criterio: el aviso aparece en la pantalla de inicio y `respaldar.py` termina con `integrity_check = ok`.
2. **Incremento 2 (decisión costosa de revertir):** disco persistente o base gestionada. Criterio: tras reiniciar el servicio la actividad creada sigue en el panel. Solo si se cumple una condición de ADR-16.
