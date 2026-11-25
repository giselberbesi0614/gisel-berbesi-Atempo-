"""Datos de demostración (RN-06: solo datos ficticios). Los usan las dos implementaciones de la fuente de datos."""
from __future__ import annotations

from datetime import date, timedelta

from ..dominio.modelos import DIAS, Actividad, Materia

COLORES = ("#6C5CE7", "#00A6A6", "#F08A5D", "#E85D75", "#3B82F6", "#8B5CF6")


def datos_demo(hoy: date):
    materias = [
        Materia(1, "Diseño de Interfaces", "Docente demo A", COLORES[0]),
        Materia(2, "Programación Web", "Docente demo B", COLORES[1]),
        Materia(3, "Matemáticas", "Docente demo C", COLORES[2]),
        Materia(4, "Investigación", "Docente demo D", COLORES[3]),
    ]
    d = lambda n: hoy + timedelta(days=n)  # noqa: E731
    actividades = [
        Actividad(1, "Prototipo de aplicación", d(1), 4, False, 1),
        Actividad(2, "Ejercicios de derivadas", d(2), 2, False, 3),
        Actividad(3, "Entrega API REST", d(4), 5, False, 2),
        Actividad(4, "Lectura y mapa conceptual", d(6), 3, False, 4),
        Actividad(5, "Wireframes iniciales", d(-2), 2, True, 1),
    ]
    disp = dict(zip(DIAS, (4.0, 3.0, 4.0, 2.0, 3.0, 2.0, 1.0)))   # float, igual que SQLite (contrato compartido)
    return materias, actividades, disp
