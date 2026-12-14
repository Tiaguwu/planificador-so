from vmsim.modelo import Paso, Resultado


def _validar(referencias, cantidad_marcos):
    if cantidad_marcos < 1:
        raise ValueError("marcos: tiene que haber al menos 1")
    if not referencias:
        raise ValueError("referencias: la cadena está vacía")


def _simular(referencias, cantidad_marcos, elegir_victima):
    """Recorrido común de FIFO, Óptimo y LRU: solo cambia cómo se elige la víctima.

    elegir_victima(i, cargadas, ultimo_uso, referencias) recibe la posición de la referencia
    actual, las páginas en memoria en el orden en que se cargaron y el último uso de cada una.
    """
    _validar(referencias, cantidad_marcos)
    marcos = [None] * cantidad_marcos
    cargadas = []            # páginas en memoria, en el orden en que se cargaron
    ultimo_uso = {}          # página -> posición de su última referencia
    modificadas = set()
    pasos = []

    for i, ref in enumerate(referencias):
        fallo = ref.pagina not in marcos
        victima = None
        a_disco = False
        if fallo:
            if None in marcos:                       # VM-7: primer marco vacío
                marcos[marcos.index(None)] = ref.pagina
            else:
                victima = elegir_victima(i, cargadas, ultimo_uso, referencias)
                cargadas.remove(victima)
                a_disco = victima in modificadas
                modificadas.discard(victima)
                marcos[marcos.index(victima)] = ref.pagina
            cargadas.append(ref.pagina)
        if ref.escritura:
            modificadas.add(ref.pagina)
        ultimo_uso[ref.pagina] = i
        pasos.append(Paso(ref, tuple(marcos), fallo, victima, a_disco))

    return Resultado(tuple(pasos))


def _primera_cargada(i, cargadas, ultimo_uso, referencias):
    return cargadas[0]


def _usada_hace_mas_tiempo(i, cargadas, ultimo_uso, referencias):
    return min(cargadas, key=lambda pagina: ultimo_uso[pagina])


def _usada_mas_tarde(i, cargadas, ultimo_uso, referencias):
    futuras = [r.pagina for r in referencias[i + 1:]]

    def proximo_uso(pagina):
        return futuras.index(pagina) if pagina in futuras else len(futuras)

    # max devuelve la primera con el valor máximo: entre las que no se usan más,
    # la primera de 'cargadas', o sea la que se cargó primero (VM-4)
    return max(cargadas, key=proximo_uso)


def fifo(referencias, cantidad_marcos):
    return _simular(referencias, cantidad_marcos, _primera_cargada)


def lru(referencias, cantidad_marcos):
    return _simular(referencias, cantidad_marcos, _usada_hace_mas_tiempo)


def optimo(referencias, cantidad_marcos):
    return _simular(referencias, cantidad_marcos, _usada_mas_tarde)

# ---------- Relojes (VM-5 y VM-9) ----------

def reloj(referencias, cantidad_marcos):
    return _simular_reloj(referencias, cantidad_marcos, _victima_reloj)


def reloj_mejorado(referencias, cantidad_marcos):
    return _simular_reloj(referencias, cantidad_marcos, _victima_reloj_mejorado)


def _simular_reloj(referencias, cantidad_marcos, buscar_victima):
    _validar(referencias, cantidad_marcos)
    n = cantidad_marcos
    marcos = [None] * n
    r = [0] * n
    m = [0] * n
    puntero = 0
    pasos = []

    for ref in referencias:
        fallo = ref.pagina not in marcos
        victima = None
        a_disco = False
        recorrido = []
        if fallo:
            if None in marcos:                       # VM-7: primer marco vacío
                marco = marcos.index(None)
            else:
                marco = buscar_victima(puntero, r, m, recorrido)
                victima = marcos[marco]
                a_disco = m[marco] == 1
            marcos[marco] = ref.pagina
            r[marco] = 1
            m[marco] = 0
            puntero = (marco + 1) % n                # el puntero queda en el siguiente
        else:
            marco = marcos.index(ref.pagina)
            r[marco] = 1                             # un acierto no mueve el puntero
        if ref.escritura:
            m[marco] = 1
        pasos.append(Paso(ref, tuple(marcos), fallo, victima, a_disco,
                          bits_r=tuple(r), bits_m=tuple(m), puntero=puntero,
                          recorrido=tuple(recorrido)))

    return Resultado(tuple(pasos))


def _victima_reloj(puntero, r, m, recorrido):
    """Busca la primera con R = 0, poniendo en 0 las R = 1 que saltea."""
    n = len(r)
    while True:
        recorrido.append(puntero)
        if r[puntero] == 0:
            return puntero
        r[puntero] = 0
        puntero = (puntero + 1) % n


def _victima_reloj_mejorado(puntero, r, m, recorrido):
    """1.ª vuelta: R = 0 y M = 0 sin tocar bits. 2.ª vuelta: R = 0 y M = 1, poniendo R en 0.
    Si no hubo víctima, se repite (ya con todos los R en 0, seguro aparece)."""
    n = len(r)
    while True:
        for k in range(n):                           # 1.ª vuelta
            marco = (puntero + k) % n
            recorrido.append(marco)
            if r[marco] == 0 and m[marco] == 0:
                return marco
        for k in range(n):                           # 2.ª vuelta
            marco = (puntero + k) % n
            recorrido.append(marco)
            if r[marco] == 0 and m[marco] == 1:
                return marco
            r[marco] = 0