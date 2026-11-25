# Contrato del servicio `registrar_actividad` (UC-02)

Código: `atempo/servicios/actividades.py` · Ruta HTTP: `POST /api/v1/actividades` · Pruebas: `tests/test_servicio_actividades.py`

| Elemento | Definición |
|---|---|
| Entrada | JSON con `nombre` (no vacío), `fecha_limite` (AAAA-MM-DD), `horas_estimadas` (número > 0) y `materia_id` (materia de la sesión). |
| Salida del servicio | `ActividadRegistrada` (DTO): `id`, `nombre`, `fecha_limite`, `horas_estimadas`, `materia_id`, `estado="pendiente"`. No expone la entidad `Actividad` ni objetos de SQLite. |
| Salida HTTP | `201` con el estado completo de la sesión (igual que antes del cambio; el contrato OpenAPI no se rompe). |
| Error de negocio | `ErrorDeDominio` → `400 {"error": "<mensaje>"}`. Cubre RN-01, horas ≤ 0, fecha inválida y materia inexistente. No persiste nada. |
| Error técnico | `DatosNoDisponibles` → `503 {"error": "No se pudieron cargar tus datos. Intenta de nuevo.", "codigo": "DATOS_NO_DISPONIBLES"}`. Sin detalles internos. El cliente puede reintentar. |
| Quién traduce | El adaptador de datos convierte `sqlite3.Error` en `DatosNoDisponibles`; la capa web convierte excepciones en HTTP. El dominio no conoce ni HTTP ni SQLite. |

Ejemplo ejecutable (memoria, sin servidor):

```
python scripts/ejemplo_registrar_actividad.py
```
