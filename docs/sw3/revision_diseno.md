# Revisión del diseño: DDS frente al código (commit `c54780a`)

Revisora: autoría compartida entre la estudiante y la IA. **No hubo revisión con otro equipo**: el proyecto tiene una sola integrante.

| ID | Hallazgo (DDS contra código) | Impacto | Estado |
|---|---|---|---|
| H-01 | DDS §13: errores de validación responden 422; el código y `openapi.yaml` responden 400 | Contrato inconsistente | Abierto. Propuesta: actualizar el DDS a 400 (todas las pruebas y el OpenAPI usan 400) |
| H-02 | DDS §13: `DATOS_NO_DISPONIBLES` 503; con la base caída el código respondía 500 con HTML | Fallo técnico sin contrato | **Cerrado** en `d488383` con `tests/test_servicio_actividades.py` |
| H-03 | DDS §7.1: baja lógica; el código ejecuta `DELETE` | Pérdida irreversible | Abierto: CR-02 |
| H-04 | DDS §3.1: «las rutas llaman a servicios»; solo `Dashboard` y `registrar_actividad` son servicios | Reglas fuera de la capa de aplicación | Parcial: `registrar_actividad` creado; el resto sigue pendiente |
| H-05 | `/salud` informa versión 0.2.0 y `openapi.yaml` 0.2.0, pero el release publicado es v0.3.0 | Versión engañosa | Abierto |
| H-06 | DDS §14 menciona `/api/v1/salud`; el código expone `/salud` | Documentación desactualizada | Abierto |
| H-07 | DDS §13: `SESION_EXPIRADA` 410; el código crea una sesión nueva sin aviso | Comportamiento distinto del diseño | Abierto |
