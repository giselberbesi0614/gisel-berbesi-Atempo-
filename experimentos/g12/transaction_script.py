"""Versión A: Transaction Script. Cada operación es un procedimiento con TODAS sus reglas en línea."""
from datetime import date

from atempo.dominio.errores import ActividadIncompleta, ErrorDeDominio, HorasInvalidas


def registrar(almacen, datos):
    nombre = str(datos.get("nombre", "")).strip()
    if not nombre:
        raise ActividadIncompleta("Falta el campo: nombre de la actividad.")
    horas = datos.get("horas_estimadas")
    if horas is None:
        raise ActividadIncompleta("Falta el campo: horas estimadas.")
    if isinstance(horas, bool) or not isinstance(horas, (int, float)) or horas <= 0:
        raise HorasInvalidas("Las horas estimadas deben ser mayores que 0.")
    if horas > 24:
        raise HorasInvalidas("Las horas estimadas no pueden superar 24.")
    try:
        fecha = date.fromisoformat(str(datos.get("fecha_limite", "")))
    except ValueError:
        raise ActividadIncompleta("Falta el campo: fecha de entrega.")
    mid = datos.get("materia_id")
    if mid is None:
        raise ActividadIncompleta("Falta el campo: materia.")
    if isinstance(mid, bool) or not isinstance(mid, int) or mid not in almacen.materias:
        raise ErrorDeDominio("Selecciona una materia válida.")
    fila = {"id": len(almacen.filas) + 1, "nombre": nombre, "fecha": fecha, "horas": float(horas), "materia": mid}
    almacen.filas.append(fila)
    return fila["id"]


def editar(almacen, id, datos):
    fila = next((f for f in almacen.filas if f["id"] == id), None)
    if fila is None:
        raise ErrorDeDominio("La actividad no existe.")
    nombre = str(datos.get("nombre", "")).strip()
    if not nombre:
        raise ActividadIncompleta("Falta el campo: nombre de la actividad.")
    horas = datos.get("horas_estimadas")
    if horas is None:
        raise ActividadIncompleta("Falta el campo: horas estimadas.")
    if isinstance(horas, bool) or not isinstance(horas, (int, float)) or horas <= 0:
        raise HorasInvalidas("Las horas estimadas deben ser mayores que 0.")
    if horas > 24:
        raise HorasInvalidas("Las horas estimadas no pueden superar 24.")
    try:
        fecha = date.fromisoformat(str(datos.get("fecha_limite", "")))
    except ValueError:
        raise ActividadIncompleta("Falta el campo: fecha de entrega.")
    mid = datos.get("materia_id")
    if mid is None:
        raise ActividadIncompleta("Falta el campo: materia.")
    if isinstance(mid, bool) or not isinstance(mid, int) or mid not in almacen.materias:
        raise ErrorDeDominio("Selecciona una materia válida.")
    fila.update(nombre=nombre, fecha=fecha, horas=float(horas), materia=mid)
    return id


def importar_lote(almacen, lote):
    """Importa varias actividades de un calendario externo; todo o nada."""
    nuevos = []
    for datos in lote:
        nombre = str(datos.get("nombre", "")).strip()
        if not nombre:
            raise ActividadIncompleta("Falta el campo: nombre de la actividad.")
        horas = datos.get("horas_estimadas")
        if horas is None:
            raise ActividadIncompleta("Falta el campo: horas estimadas.")
        if isinstance(horas, bool) or not isinstance(horas, (int, float)) or horas <= 0:
            raise HorasInvalidas("Las horas estimadas deben ser mayores que 0.")
        if horas > 24:
            raise HorasInvalidas("Las horas estimadas no pueden superar 24.")
        try:
            fecha = date.fromisoformat(str(datos.get("fecha_limite", "")))
        except ValueError:
            raise ActividadIncompleta("Falta el campo: fecha de entrega.")
        mid = datos.get("materia_id")
        if mid is None:
            raise ActividadIncompleta("Falta el campo: materia.")
        if isinstance(mid, bool) or not isinstance(mid, int) or mid not in almacen.materias:
            raise ErrorDeDominio("Selecciona una materia válida.")
        nuevos.append({"nombre": nombre, "fecha": fecha, "horas": float(horas), "materia": mid})
    for n in nuevos:
        almacen.filas.append({"id": len(almacen.filas) + 1, **n})
    return len(nuevos)
