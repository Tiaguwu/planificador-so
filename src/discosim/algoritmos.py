from discosim.modelo import Paso, Recorrido, Sentido, TipoPaso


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


def sstf(peticiones, posicion, sentido):
    pendientes = list(peticiones)
    pasos = []
    while pendientes:
        elegida = min(pendientes, key=lambda p: _clave_sstf(p, posicion, sentido))
        if elegida.pista != posicion:
            sentido = Sentido.CRECIENTE if elegida.pista > posicion else Sentido.DECRECIENTE
        pasos.append(Paso(TipoPaso.ATENCION, posicion, elegida.pista, elegida))
        posicion = elegida.pista
        pendientes.remove(elegida)
    return Recorrido(tuple(pasos))


def _clave_sstf(peticion, posicion, sentido):
    distancia = abs(peticion.pista - posicion)
    en_el_sentido = (peticion.pista > posicion) == (sentido == Sentido.CRECIENTE)
    return (distancia, not en_el_sentido, peticion.numero)