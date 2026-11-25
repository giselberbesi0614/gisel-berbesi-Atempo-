"""Almacén mínimo común a las dos versiones del experimento (guía 12): solo guarda lo que le entregan."""


class Almacen:
    def __init__(self, materias=(1, 2, 3)):
        self.materias = set(materias)
        self.filas = []           # lo que cada versión decide guardar (dicts o entidades)

    def listar(self):
        return [self.filas[i] for i in range(len(self.filas))]
