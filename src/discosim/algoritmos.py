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


def scan(peticiones, posicion, sentido, maximo):
    pasos, _, _ = _barrer(peticiones, posicion, sentido, "scan", maximo)
    return Recorrido(pasos)


def look(peticiones, posicion, sentido):
    pasos, _, _ = _barrer(peticiones, posicion, sentido, "look")
    return Recorrido(pasos)


def cscan(peticiones, posicion, sentido, maximo):
    pasos, _, _ = _barrer(peticiones, posicion, sentido, "cscan", maximo)
    return Recorrido(pasos)


def clook(peticiones, posicion, sentido):
    pasos, _, _ = _barrer(peticiones, posicion, sentido, "clook")
    return Recorrido(pasos)


def _barrer(peticiones, posicion, sentido, modo, maximo=None, sublista=None):
    """Atiende las peticiones barriendo en el sentido dado.
    Devuelve los pasos, la posición final y el sentido final."""
    pendientes = list(peticiones)
    pasos = []
    while pendientes:
        sube = sentido == Sentido.CRECIENTE
        adelante = [p for p in pendientes if (p.pista >= posicion if sube else p.pista <= posicion)]
        adelante.sort(key=lambda p: (abs(p.pista - posicion), p.numero))
        for p in adelante:
            pasos.append(Paso(TipoPaso.ATENCION, posicion, p.pista, p, sublista))
            posicion = p.pista
            pendientes.remove(p)
        if not pendientes:
            break

        extremo = maximo if sube else 0
        opuesto = 0 if sube else maximo
        if modo in ("scan", "cscan") and posicion != extremo:
            pasos.append(Paso(TipoPaso.EXTREMO, posicion, extremo, sublista=sublista))
            posicion = extremo
        if modo in ("scan", "look"):
            sentido = Sentido.DECRECIENTE if sube else Sentido.CRECIENTE
        elif modo == "cscan":
            pasos.append(Paso(TipoPaso.RETORNO, posicion, opuesto, sublista=sublista))
            posicion = opuesto
        else:  # clook: salta a la petición más lejana del otro lado
            destino = min(p.pista for p in pendientes) if sube else max(p.pista for p in pendientes)
            pasos.append(Paso(TipoPaso.RETORNO, posicion, destino, sublista=sublista))
            posicion = destino
    return tuple(pasos), posicion, sentido


def nstep_scan(peticiones, posicion, sentido, maximo, n):
    return _por_sublistas(_sublistas_de_n(peticiones, n), posicion, sentido, "scan", maximo)


def nstep_look(peticiones, posicion, sentido, n):
    """Como N-STEP-SCAN, pero cada sublista se atiende con LOOK (DI-26)."""
    return _por_sublistas(_sublistas_de_n(peticiones, n), posicion, sentido, "look")


def fscan(peticiones, posicion, sentido, maximo, k):
    return _por_sublistas(_dos_listas(peticiones, k), posicion, sentido, "scan", maximo)


def flook(peticiones, posicion, sentido, k):
    """Como F-SCAN, pero cada lista se atiende con LOOK (DI-26)."""
    return _por_sublistas(_dos_listas(peticiones, k), posicion, sentido, "look")


def _sublistas_de_n(peticiones, n):
    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
        raise ValueError("n debe ser un entero mayor o igual que 1")
    return [tuple(peticiones[i:i + n]) for i in range(0, len(peticiones), n)]


def _dos_listas(peticiones, k):
    if isinstance(k, bool) or not isinstance(k, int) or not 1 <= k <= len(peticiones):
        raise ValueError(f"k debe ser un entero entre 1 y {len(peticiones)}")
    sublistas = [tuple(peticiones[:k])]
    if k < len(peticiones):
        sublistas.append(tuple(peticiones[k:]))
    return sublistas


def _por_sublistas(sublistas, posicion, sentido, modo, maximo=None):
    pasos = []
    for numero, sublista in enumerate(sublistas, start=1):
        nuevos, posicion, sentido = _barrer(sublista, posicion, sentido, modo, maximo, numero)
        pasos.extend(nuevos)
    return Recorrido(tuple(pasos), tuple(sublistas))