from discosim.modelo import Paso, Recorrido, TipoPaso


def fifo(peticiones, posicion):
    return Recorrido(_atender_en_orden(peticiones, posicion))


def lifo(peticiones, posicion):
    return Recorrido(_atender_en_orden(list(reversed(peticiones)), posicion))


def _atender_en_orden(peticiones, posicion):
    pasos = []
    for p in peticiones:
        pasos.append(Paso(TipoPaso.ATENCION, posicion, p.pista, p))
        posicion = p.pista
    return tuple(pasos)