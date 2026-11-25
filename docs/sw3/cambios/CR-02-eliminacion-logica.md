# CR-02 · Eliminación lógica de actividades (DDS §7.1 y UC-08)

- **Estado:** Pendiente de decisión. Redactada con asistencia de IA el 24 de noviembre de 2026.
- **Hallazgo de origen:** H-03 de `docs/sw3/revision_diseno.md`. El DDS dice «las actividades no se eliminan físicamente» y el código ejecuta `DELETE FROM actividad`.
- **Versiones afectadas:** DDS (sección 7.1, tabla de estados T-05/T-06), esquema SQLite v1, `docs/openapi.yaml`.
- **Impacto:** nueva columna `estado` y migración v2; consultas que filtran eliminadas; pruebas `test_contrato_fuente` y `test_api` (la eliminación deja de borrar); riesgo: la lectura debe excluir las eliminadas en todas partes (RN-04 y recomendaciones).
- **Decisión posible:** (a) implementar la baja lógica; (b) actualizar el DDS a «eliminación física». Responsable: la autora. [PENDIENTE: decidir]
- **Verificación prevista:** prueba que elimina, cuenta 404 sobre la actividad y comprueba que la carga no cambia.
