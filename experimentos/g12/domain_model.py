"""Versión B: Domain Model. Las reglas viven en la entidad ActividadDM; las operaciones solo orquestan.

La entidad es propia del experimento (copia reducida de atempo.dominio.modelos.Actividad) para que cambiar la regla
aquí no altere el producto.
"""
from dataclasses import dataclass, replace
from datetime import date

from atempo.dominio.errores import ActividadIncompleta, ErrorDeDominio, HorasInvalidas


@dataclass(frozen=True)
class ActividadDM:
    id: int
    nombre: str
    fecha_limite: date
    horas_estimadas: float
    materia_id: int

    def __post_init__(self):
        if not self.nombre or not self.nombre.strip():
            raise ActividadIncompleta("Falta el campo: nombre de la actividad.")
        if not isinstance(self.fecha_limite, date):
            raise ActividadIncompleta("Falta el campo: fecha de entrega.")
        if self.horas_estimadas is None:
            raise ActividadIncompleta("Falta el campo: horas estimadas.")
        if isinstance(self.horas_estimadas, bool) or not isinstance(self.horas_estimadas, (int, float)) \
                or self.horas_estimadas <= 0:
            raise HorasInvalidas("Las horas estimadas deben ser mayores que 0.")
        if self.horas_estimadas > 24:
            raise HorasInvalidas("Las horas estimadas no pueden superar 24.")
        object.__setattr__(self, "nombre", self.nombre.strip())


def _construir(almacen, id, datos):
    try:
        fecha = date.fromisoformat(str(datos.get("fecha_limite", "")))
    except ValueError:
        fecha = None
    mid = datos.get("materia_id")
    if mid is None:
        raise ActividadIncompleta("Falta el campo: materia.")
    if isinstance(mid, bool) or not isinstance(mid, int) or mid not in almacen.materias:
        raise ErrorDeDominio("Selecciona una materia válida.")
    return ActividadDM(id, str(datos.get("nombre", "")), fecha, datos.get("horas_estimadas"), mid)


def registrar(almacen, datos):
    a = _construir(almacen, len(almacen.filas) + 1, datos)
    almacen.filas.append(a)
    return a.id


def editar(almacen, id, datos):
    previa = next((f for f in almacen.filas if f.id == id), None)
    if previa is None:
        raise ErrorDeDominio("La actividad no existe.")
    almacen.filas[almacen.filas.index(previa)] = replace(_construir(almacen, id, datos))
    return id


def importar_lote(almacen, lote):
    base = len(almacen.filas)
    nuevas = [_construir(almacen, base + i + 1, d) for i, d in enumerate(lote)]
    almacen.filas.extend(nuevas)
    return len(nuevas)
