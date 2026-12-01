# ADR-18 · Modelo de servicio en la nube para Atempo (IaaS, PaaS o SaaS)

- **Estado:** Propuesta, redactada con asistencia de IA el 24 de noviembre de 2026.
- **Requisitos:** RNF-03 (HTTPS), RNF-06 (costo), RNF-07 (disponibilidad sin compromiso), una sola desarrolladora.

## Alternativas
| | IaaS (máquina virtual) | PaaS (Render desde Dockerfile) | SaaS (agenda ya hecha) |
|---|---|---|---|
| Qué administra el equipo | SO, parches, runtime, TLS, aplicación, datos, respaldos | Aplicación, imagen, datos, respaldos | Solo la configuración de la cuenta |
| Costo | No consultado | 0 USD (gratuito) o 7 USD/mes (Starter), verificado el 24-nov-2026 | No consultado |
| Soporte | Propio | Del proveedor para la plataforma; propio para el contenedor | Del proveedor |
| Restricción | Más tareas de operación para una sola persona | Disco efímero y reinicios a criterio del proveedor en el plan gratuito | No es Atempo: se pierde el cálculo propio (RF-03) y el objetivo del curso |

## Decisión propuesta
**PaaS (Render)**. Reduce tareas de operación (SO, TLS) frente a IaaS y conserva el producto propio frente a SaaS. Es una nube pública (NIST).

## Responsabilidades
Ver la matriz en la ficha FPI-III-16 y `docs/sw3/evidencia/g16_procedimiento.txt`.

## Consecuencias y límites
Dependencia de un proveedor, reinicios sin aviso y datos efímeros en el plan gratuito. El procedimiento reproducible se probó en local (sin Docker ni gunicorn en el entorno de trabajo); el despliegue en Render se observó el 7 de noviembre de 2026.
