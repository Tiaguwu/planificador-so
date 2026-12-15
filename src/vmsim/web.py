"""JSON para la página de memoria virtual: simular un algoritmo y comparar los cinco."""

from vmsim import algoritmos
from vmsim.accesos import simular_accesos
from vmsim.direcciones import bits_desplazamiento, leer_direcciones
from vmsim.ejemplos import EJEMPLOS, EJEMPLOS_TRADUCCION
from vmsim.tlb import POLITICAS
from vmsim.modelo import Referencia, leer_referencias

ALGORITMOS = {
    "OPTIMO": ("Óptimo", algoritmos.optimo),
    "FIFO": ("FIFO", algoritmos.fifo),
    "LRU": ("LRU", algoritmos.lru),
    "RELOJ": ("Reloj", algoritmos.reloj),
    "RELOJ_MEJORADO": ("Reloj mejorado", algoritmos.reloj_mejorado),
}
MAXIMO_MARCOS = 20
MAXIMO_TLB = 16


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


def traducir_accesos(datos):
    """Etapa 2: traducción de cada dirección con TLB y paginación por demanda (VM-24)."""
    try:
        direcciones = _leer_direcciones(datos)
        tamanio = _leer_entero(datos, "tamanio_pagina", "tamaño de página")
        bits = bits_desplazamiento(tamanio)
        marcos = _leer_marcos(datos)
        clave = _leer_algoritmo(datos)
        entradas = _leer_entero(datos, "entradas_tlb", "entradas de la TLB")
        if not 1 <= entradas <= MAXIMO_TLB:
            raise ValueError(f"entradas de la TLB: tiene que estar entre 1 y {MAXIMO_TLB}")
        reemplazo = str(datos.get("reemplazo_tlb", "")).upper()
        if reemplazo not in POLITICAS:
            raise ValueError(f"reemplazo de la TLB: '{datos.get('reemplazo_tlb')}' no existe (opciones: FIFO, LRU)")
        t_tlb = _leer_tiempo(datos, "t_tlb", "tiempo de TLB")
        t_mem = _leer_tiempo(datos, "t_mem", "tiempo de memoria")
        t_fallo = _leer_tiempo(datos, "t_fallo", "tiempo de fallo", defecto=0)
        resultado = simular_accesos(
            direcciones, tamanio_pagina=tamanio, marcos=marcos, algoritmo=ALGORITMOS[clave][1],
            entradas_tlb=entradas, reemplazo_tlb=reemplazo, t_tlb=t_tlb, t_mem=t_mem, t_fallo=t_fallo)
    except ValueError as error:
        return {"error": str(error)}

    return {
        "algoritmo": clave,
        "nombre": ALGORITMOS[clave][0],
        "reemplazo_tlb": reemplazo,
        "tamanio_pagina": tamanio,
        "bits_desplazamiento": bits,
        "marcos": marcos,
        "entradas_tlb": entradas,
        "t_tlb": t_tlb, "t_mem": t_mem, "t_fallo": t_fallo,
        "accesos": [_acceso_a_dict(a) for a in resultado.accesos],
        "aciertos_tlb": resultado.aciertos_tlb,
        "fallos_pagina": resultado.fallos_pagina,
        "tasa_aciertos": resultado.tasa_aciertos,
        "tasa_fallos_pagina": resultado.tasa_fallos_pagina,
        "tae_clase": resultado.tae_clase,
        "tae_simulado": resultado.tae_simulado,
        "tae_formula": resultado.tae_formula,
    }


def ejemplos_traduccion():
    return [{"nombre": e["nombre"], "datos": e["datos"], "conclusion": e["conclusion"]} for e in EJEMPLOS_TRADUCCION]


# ---------- Lectura de datos ----------

def _leer_referencias(datos):
    valor = datos.get("referencias", "")
    if isinstance(valor, list):
        valor = ", ".join(str(v) for v in valor)
    if not str(valor).strip():
        raise ValueError("referencias: escribí al menos una página")
    return leer_referencias(str(valor))


def _leer_direcciones(datos):
    valor = datos.get("direcciones", "")
    if isinstance(valor, list):
        valor = ", ".join(str(v) for v in valor)
    if not str(valor).strip():
        raise ValueError("direcciones: escribí al menos una dirección")
    return leer_direcciones(str(valor))


def _leer_entero(datos, clave, nombre):
    try:
        return int(datos.get(clave))
    except (TypeError, ValueError):
        raise ValueError(f"{nombre}: tiene que ser un número entero") from None


def _leer_tiempo(datos, clave, nombre, defecto=None):
    valor = datos.get(clave, defecto)
    if valor in ("", None):
        if defecto is None:
            raise ValueError(f"{nombre}: falta el dato")
        valor = defecto
    try:
        tiempo = float(str(valor).replace(",", "."))
    except ValueError:
        raise ValueError(f"{nombre}: tiene que ser un número") from None
    if tiempo < 0:
        raise ValueError(f"{nombre}: no puede ser negativo")
    return tiempo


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


def _acceso_a_dict(a):
    return {
        "direccion": a.direccion, "escritura": a.escritura,
        "pagina": a.pagina, "desplazamiento": a.desplazamiento,
        "acierto_tlb": a.acierto_tlb, "fallo_pagina": a.fallo_pagina,
        "marco": a.marco, "fisica": a.fisica, "tiempo": a.tiempo,
        "victima": a.victima, "a_disco": a.a_disco, "invalidada": a.invalidada, "sale_tlb": a.sale_tlb,
        "tlb": [list(e) if e is not None else None for e in a.tlb],
        "marcos": list(a.marcos),
    }


def _indicadores(resultado):
    return {
        "fallos": resultado.fallos,
        "reemplazos": resultado.reemplazos,
        "escrituras": resultado.escrituras,
        "tasa": resultado.tasa,
    }
