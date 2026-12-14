"""Algoritmos de reemplazo de páginas. Cada uno devuelve un Resultado con un Paso por referencia."""

from collections import deque

from vmsim.modelo import Paso, Resultado


def _validar(referencias, cantidad_marcos):
    if cantidad_marcos < 1:
        raise ValueError("marcos: tiene que haber al menos 1")
    if not referencias:
        raise ValueError("referencias: la cadena está vacía")


def fifo(referencias, cantidad_marcos):
    _validar(referencias, cantidad_marcos)
    marcos = [None] * cantidad_marcos
    orden = deque()          # páginas en el orden en que se cargaron
    modificadas = set()
    pasos = []

    for ref in referencias:
        fallo = ref.pagina not in marcos
        victima = None
        a_disco = False
        if fallo:
            if None in marcos:                       # VM-7: primer marco vacío
                marcos[marcos.index(None)] = ref.pagina
            else:
                victima = orden.popleft()
                a_disco = victima in modificadas
                modificadas.discard(victima)
                marcos[marcos.index(victima)] = ref.pagina
            orden.append(ref.pagina)
        if ref.escritura:
            modificadas.add(ref.pagina)
        pasos.append(Paso(ref, tuple(marcos), fallo, victima, a_disco))

    return Resultado(tuple(pasos))