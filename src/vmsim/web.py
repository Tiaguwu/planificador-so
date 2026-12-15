"""JSON para la página de memoria virtual: simular un algoritmo y comparar los cinco."""

from vmsim import algoritmos
from vmsim.ejemplos import EJEMPLOS
from vmsim.modelo import Referencia, leer_referencias

ALGORITMOS = {
    "OPTIMO": ("Óptimo", algoritmos.optimo),
    "FIFO": ("FIFO", algoritmos.fifo),
    "LRU": ("LRU", algoritmos.lru),
    "RELOJ": ("Reloj", algoritmos.reloj),
    "RELOJ_MEJORADO": ("Reloj mejorado", algoritmos.reloj_mejorado),
}
MAXIMO_MARCOS = 20


def simular(datos):
    try:
        referencias = _leer_referencias(datos)
        marcos = _leer_marcos(datos)
        clave = _leer_algoritmo(datos)
    except ValueError as error:
        return {"error": str(error)}

    nombre, funcion = ALGORITMOS[clave]
    resultado = funcion(referencias, marcos)
    return {
        "algoritmo": clave,
        "nombre": nombre,
        "marcos": marcos,
        "referencias": [_referencia_a_dict(r) for r in referencias],
        "pasos": [_paso_a_dict(p) for p in resultado.pasos],
        **_indicadores(resultado),
    }


def comparar(datos):
    """Los cinco algoritmos con los mismos datos, y los fallos de cada uno de 1 marco en adelante
    (la curva donde se ve la anomalía de Belady)."""
    try:
        referencias = _leer_referencias(datos)
        marcos = _leer_marcos(datos)
    except ValueError as error:
        return {"error": str(error)}

    distintas = len({r.pagina for r in referencias})
    hasta = max(marcos, distintas)
    comparacion = []
    for clave, (nombre, funcion) in ALGORITMOS.items():
        comparacion.append({
            "algoritmo": clave,
            "nombre": nombre,
            **_indicadores(funcion(referencias, marcos)),
            "curva": [funcion(referencias, n).fallos for n in range(1, hasta + 1)],
        })
    return {"comparacion": comparacion, "marcos": marcos, "curva_marcos": list(range(1, hasta + 1))}


def ejemplos():
    """Los ejemplos para la página, con el nombre visible de los ganadores (VM-14)."""
    return [
        {
            "nombre": e["nombre"],
            "datos": e["datos"],
            "ganadores": [ALGORITMOS[c][0] for c in ALGORITMOS if c in e.get("ganadores", ())],
            "conclusion": e["conclusion"],
        }
        for e in EJEMPLOS
    ]


# ---------- Lectura de datos ----------

def _leer_referencias(datos):
    valor = datos.get("referencias", "")
    if isinstance(valor, list):
        valor = ", ".join(str(v) for v in valor)
    if not str(valor).strip():
        raise ValueError("referencias: escribí al menos una página")
    return leer_referencias(str(valor))


def _leer_marcos(datos):
    try:
        marcos = int(datos.get("marcos"))
    except (TypeError, ValueError):
        raise ValueError("marcos: tiene que ser un número entero") from None
    if not 1 <= marcos <= MAXIMO_MARCOS:
        raise ValueError(f"marcos: tiene que estar entre 1 y {MAXIMO_MARCOS}")
    return marcos


def _leer_algoritmo(datos):
    clave = str(datos.get("algoritmo", "")).upper()
    if clave not in ALGORITMOS:
        raise ValueError(f"algoritmo: '{datos.get('algoritmo')}' no existe (opciones: {', '.join(ALGORITMOS)})")
    return clave


# ---------- A JSON ----------

def _referencia_a_dict(referencia: Referencia):
    return {"pagina": referencia.pagina, "escritura": referencia.escritura}


def _paso_a_dict(paso):
    return {
        "pagina": paso.referencia.pagina,
        "escritura": paso.referencia.escritura,
        "marcos": list(paso.marcos),
        "fallo": paso.fallo,
        "victima": paso.victima,
        "a_disco": paso.a_disco,
        "bits_r": list(paso.bits_r) if paso.bits_r is not None else None,
        "bits_m": list(paso.bits_m) if paso.bits_m is not None else None,
        "puntero": paso.puntero,
        "recorrido": list(paso.recorrido),
    }


def _indicadores(resultado):
    return {
        "fallos": resultado.fallos,
        "reemplazos": resultado.reemplazos,
        "escrituras": resultado.escrituras,
        "tasa": resultado.tasa,
    }
