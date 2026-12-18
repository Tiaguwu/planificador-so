"""Cadenas de ejemplo: una por estrategia, en la que esa estrategia es la mejor en taT (DI-21)."""

_DISCO = {"stm": 20, "vr": 10000, "tt1s": 0.09375, "tb": 2, "tp": 2000,
          "n": 5, "k": 6, "modelo": "proporcional"}

_FIFO = [950, 900, 850, 800, 1010, 1040, 1080, 1130, 1200, 1300, 1400, 1500, 1600, 1750, 1900]


def _datos(algoritmo, pistas, pc, sc="C"):
    return {**_DISCO, "algoritmo": algoritmo, "pistas": pistas, "pc": pc, "sc": sc}


EJEMPLOS = [
    {
        "nombre": "FIFO gana",
        "datos": _datos("FIFO", _FIFO, pc=1000),
        "ganadores": {"FIFO"},
        "conclusion": (
            "La cadena llega en el orden óptimo: primero el lado corto y después el largo. "
            "LOOK sigue el sentido creciente y va primero al lado largo; a SSTF lo tienta la 1010. "
            "FIFO gana por casualidad del orden de llegada, no por decidir bien."
        ),
    },
    {
        "nombre": "LIFO gana",
        "datos": _datos("LIFO", _FIFO[::-1], pc=1000),
        "ganadores": {"LIFO"},
        "conclusion": (
            "Es la cadena de FIFO al revés: LIFO gana porque el orden inverso de llegada "
            "resulta ser el óptimo. Igual que FIFO, es casualidad."
        ),
    },
    {
        "nombre": "SSTF gana",
        "datos": _datos("SSTF", [100, 1000, 1050, 200, 2000, 550, 500, 220, 220, 700, 1000,
                                 1500, 300, 1800, 50], pc=320),
        "ganadores": {"SSTF"},
        "conclusion": (
            "Hay grupos de peticiones cerca de la cabeza y SSTF las atiende sin cruzar el disco. "
            "LOOK sigue el sentido hasta 2000 y después vuelve hasta 50. "
            "El costo de SSTF: las peticiones lejanas pueden esperar mucho (inanición)."
        ),
    },
    {
        "nombre": "LOOK gana",
        "datos": _datos("LOOK", [1500, 980, 1100, 1900, 960, 1300, 100, 1030, 940, 1700, 1200,
                                 1050, 1600, 1800, 1400], pc=1000),
        "ganadores": {"LOOK"},
        "conclusion": (
            "El grupo 940-980, cerca y contra el sentido, tienta a SSTF: baja, sube hasta 1900 "
            "y vuelve a cruzar el disco hasta 100. LOOK sube una vez y baja una vez; "
            "SCAN hace lo mismo pero va de más hasta el extremo."
        ),
    },
    {
        "nombre": "Empate de los barridos (SCAN, C-SCAN, C-LOOK, N-STEP y F)",
        "datos": _datos("SCAN", [100, 250, 400, 500, 650, 800, 900, 1100, 1250, 1400, 1500,
                                 1650, 1800, 1900, 2000], pc=0),
        "ganadores": {"SCAN", "CSCAN", "LOOK", "CLOOK", "NSTEP", "FSCAN", "NSTEPLOOK", "FLOOK", "SSTF", "FIFO"},
        "conclusion": (
            "Todas las peticiones están adelante y la última en el extremo: SCAN no recorre de más, "
            "C-SCAN y C-LOOK no saltan y las sublistas van en el mismo sentido (N-STEP y F, con SCAN "
            "o con LOOK). Es su mejor caso, "
            "porque en distancia nunca pueden recorrer menos que LOOK (suman la ida al extremo o el "
            "retorno). Su ventaja es la equidad: ninguna petición espera más de un barrido."
        ),
    },
]
