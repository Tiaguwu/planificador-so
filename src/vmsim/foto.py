"""Elegir la víctima a partir de una foto de la tabla de páginas (VM-42): TP 5, ejercicio 2.

No hay cadena de referencias: solo el estado de cada página en el momento del fallo
(cuándo se cargó, cuándo se usó por última vez y sus bits R y M).
"""

from dataclasses import dataclass

NOMBRES_CLASE = ("0-0", "0-1", "1-0", "1-1")


@dataclass(frozen=True)
class PaginaFoto:
    pagina: str
    cargada: int
    ultima_ref: int
    r: int
    m: int

    @property
    def clase(self):
        """Clase NRU: 0 = no referenciada ni modificada … 3 = referenciada y modificada."""
        return 2 * self.r + self.m


def _validar(paginas):
    if not paginas:
        raise ValueError("la foto tiene que tener al menos una página")
    vistas = set()
    for p in paginas:
        if p.pagina in vistas:
            raise ValueError(f"la página {p.pagina} está repetida")
        vistas.add(p.pagina)
        if p.r not in (0, 1):
            raise ValueError(f"página {p.pagina}: el bit R tiene que ser 0 o 1")
        if p.m not in (0, 1):
            raise ValueError(f"página {p.pagina}: el bit M tiene que ser 0 o 1")
        if p.ultima_ref < p.cargada:
            raise ValueError(f"página {p.pagina}: no puede usarse ({p.ultima_ref}) antes de cargarse ({p.cargada})")


def _segunda_oportunidad(paginas):
    """Recorre en orden de carga; a la que tiene R = 1 se lo borra y pasa al final."""
    cola = [[p.pagina, p.r] for p in sorted(paginas, key=lambda p: p.cargada)]
    recorrido = []
    while True:
        pagina, r = cola.pop(0)
        recorrido.append((pagina, r))
        if r == 0:
            return pagina, recorrido
        cola.append([pagina, 0])


def elegir_victimas(paginas):
    """La víctima de NRU, FIFO, LRU y segunda oportunidad. Los empates de FIFO y LRU, por el orden de la tabla."""
    _validar(paginas)
    clase = min(p.clase for p in paginas)
    empatadas = [p for p in paginas if p.clase == clase]
    nru = min(empatadas, key=lambda p: p.cargada)             # desempate: la más vieja
    segunda, recorrido = _segunda_oportunidad(paginas)
    return {
        "NRU": {"victima": nru.pagina, "clase": clase, "empatadas": [p.pagina for p in empatadas]},
        "FIFO": {"victima": min(paginas, key=lambda p: p.cargada).pagina},
        "LRU": {"victima": min(paginas, key=lambda p: p.ultima_ref).pagina},
        "SEGUNDA": {"victima": segunda, "recorrido": recorrido},
    }


def leer_foto(texto):
    """Un renglón por página: página, cargada, última referencia, R, M."""
    paginas = []
    for n, renglon in enumerate(texto.splitlines(), start=1):
        if not renglon.strip():
            continue
        partes = [x.strip() for x in renglon.split(",")]
        if len(partes) != 5:
            raise ValueError(f"renglón {n}: tiene que tener página, cargada, última referencia, R y M")
        try:
            cargada, ultima, r, m = (int(x) for x in partes[1:])
        except ValueError:
            raise ValueError(f"renglón {n}: cargada, última referencia, R y M tienen que ser números enteros") from None
        paginas.append(PaginaFoto(partes[0], cargada, ultima, r, m))
    return paginas


def victima_desde_texto(datos):
    """POST /memoria-virtual/api/victima con {"texto": ...}."""
    try:
        paginas = leer_foto(str(datos.get("texto", "")))
        victimas = elegir_victimas(paginas)
    except ValueError as error:
        return {"error": str(error)}
    victimas["SEGUNDA"]["recorrido"] = [list(paso) for paso in victimas["SEGUNDA"]["recorrido"]]
    return {
        "paginas": [{"pagina": p.pagina, "cargada": p.cargada, "ultima_ref": p.ultima_ref,
                     "r": p.r, "m": p.m, "clase": p.clase} for p in paginas],
        "victimas": victimas,
    }
