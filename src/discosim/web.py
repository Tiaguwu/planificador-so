import re

from discosim import algoritmos
from discosim.ejemplos import EJEMPLOS
from discosim.modelo import Peticion, Sentido, TipoPaso
from discosim.tiempos import calcular_tiempos

ALGORITMOS = {
    "FIFO": "FIFO",
    "LIFO": "LIFO",
    "SSTF": "SSTF",
    "SCAN": "SCAN",
    "CSCAN": "C-SCAN",
    "LOOK": "LOOK",
    "CLOOK": "C-LOOK",
    "NSTEP": "N-STEP-SCAN",
    "FSCAN": "F-SCAN",
    "NSTEPLOOK": "N-STEP-LOOK",
    "FLOOK": "F-LOOK",
}
SIN_SENTIDO = {"FIFO", "LIFO"}


def simular(datos):
    try:
        disco = _leer_disco(datos)
        algoritmo = _leer_algoritmo(datos)
        sentido = _leer_sentido(datos, disco, algoritmo)
        parametro = _leer_parametro(datos, algoritmo, len(disco["peticiones"]))
    except ValueError as error:
        return {"error": str(error)}

    recorrido = _ejecutar(algoritmo, disco, sentido, parametro)
    tiempos = _tiempos(recorrido, disco)
    return {
        "algoritmo": ALGORITMOS[algoritmo],
        "sentido": sentido.name if sentido else None,
        "posicion": disco["pc"],
        "tp": disco["tp"],
        "peticiones": [{"numero": p.numero, "pista": p.pista} for p in disco["peticiones"]],
        "sublistas": [[p.numero for p in s] for s in recorrido.sublistas],
        "pasos": _pasos_con_contexto(recorrido, disco["peticiones"], sentido),
        "distancia_total": recorrido.distancia_total,
        "tiempos": _tiempos_a_dict(tiempos),
    }


def comparar(datos):
    try:
        disco = _leer_disco(datos)
        cantidad = len(disco["peticiones"])
        sentido = _leer_sentido(datos, disco, "SCAN")
        n = _leer_parametro(datos, "NSTEP", cantidad)
        k = _leer_parametro(datos, "FSCAN", cantidad)
    except ValueError as error:
        return {"error": str(error)}

    comparacion = []
    for clave, nombre in ALGORITMOS.items():
        parametro = n if clave in ("NSTEP", "NSTEPLOOK") else k if clave in ("FSCAN", "FLOOK") else None
        recorrido = _ejecutar(clave, disco, sentido, parametro)
        tiempos = _tiempos(recorrido, disco)
        comparacion.append({
            "algoritmo": clave,
            "nombre": nombre,
            "distancia_total": recorrido.distancia_total,
            "cantidad_stm": tiempos.cantidad_stm,
            "tat": tiempos.tat,
        })
    return {"comparacion": comparacion}


# ---------- Lectura de datos ----------

def ejemplos():
    """Los ejemplos del paso 8 en JSON: pistas como texto (para el cuadro de la cadena) y ganadores como lista."""
    return [
        {
            "nombre": e["nombre"],
            "datos": {**e["datos"], "pistas": ", ".join(map(str, e["datos"]["pistas"]))},
            "ganadores": [ALGORITMOS[a] for a in ALGORITMOS if a in e["ganadores"]],
            "conclusion": e["conclusion"],
        }
        for e in EJEMPLOS
    ]


def _leer_disco(datos):
    disco = {
        "stm": _leer_numero(datos, "stm", 0),
        "vr": _leer_numero(datos, "vr", 1),
        "tt1s": _leer_numero(datos, "tt1s", 0),
        "tb": _leer_numero(datos, "tb", 1, entero=True),
        "tp": _leer_numero(datos, "tp", 1, entero=True),
    }
    disco["pc"] = _leer_numero(datos, "pc", 0, entero=True)
    if disco["pc"] > disco["tp"]:
        raise ValueError(f"pc debe estar entre 0 y {disco['tp']}")
    disco["modelo"] = datos.get("modelo", "promedio")
    if disco["modelo"] not in ("promedio", "proporcional", "recorrido"):
        raise ValueError("modelo debe ser 'promedio', 'proporcional' o 'recorrido'")
    disco["t_recorrido"] = None
    if disco["modelo"] == "recorrido":
        disco["t_recorrido"] = _leer_numero(datos, "t_recorrido", 0)
        if disco["t_recorrido"] <= 0:
            raise ValueError("t_recorrido debe ser un número mayor que 0")
    disco["peticiones"] = _leer_peticiones(datos.get("pistas"), disco["tp"])
    return disco


def _leer_peticiones(entrada, tp):
    if isinstance(entrada, str):
        textos = [t for t in re.split(r"[,;\s]+", entrada) if t]
        try:
            pistas = [int(t) for t in textos]
        except ValueError:
            raise ValueError("pistas: cada pista debe ser un número entero") from None
    elif isinstance(entrada, list):
        pistas = entrada
    else:
        raise ValueError("pistas debe ser un texto o una lista de números")
    if not pistas:
        raise ValueError("pistas: la cadena no tiene peticiones")
    for numero, pista in enumerate(pistas, start=1):
        if isinstance(pista, bool) or not isinstance(pista, int) or not 0 <= pista <= tp:
            raise ValueError(f"pistas: la petición {numero} pide la pista {pista}, fuera de 0 a {tp}")
    return [Peticion(numero, pista) for numero, pista in enumerate(pistas, start=1)]


def _leer_algoritmo(datos):
    algoritmo = datos.get("algoritmo")
    if algoritmo not in ALGORITMOS:
        raise ValueError("algoritmo debe ser uno de: " + ", ".join(ALGORITMOS))
    return algoritmo


def _leer_sentido(datos, disco, algoritmo):
    if algoritmo in SIN_SENTIDO:
        return None
    if disco["pc"] == 0:
        return Sentido.CRECIENTE
    if disco["pc"] == disco["tp"]:
        return Sentido.DECRECIENTE
    sc = datos.get("sc")
    if sc == "C":
        return Sentido.CRECIENTE
    if sc == "D":
        return Sentido.DECRECIENTE
    raise ValueError("sc debe ser 'C' (creciente) o 'D' (decreciente)")


def _leer_parametro(datos, algoritmo, cantidad):
    if algoritmo in ("NSTEP", "NSTEPLOOK"):
        return _leer_numero(datos, "n", 1, entero=True)
    if algoritmo in ("FSCAN", "FLOOK"):
        k = _leer_numero(datos, "k", 1, entero=True)
        if k > cantidad:
            raise ValueError(f"k debe estar entre 1 y {cantidad}")
        return k
    return None


def _leer_numero(datos, campo, minimo, entero=False):
    valor = datos.get(campo)
    tipos_validos = int if entero else (int, float)
    if isinstance(valor, bool) or not isinstance(valor, tipos_validos) or valor < minimo:
        tipo = "un entero" if entero else "un número"
        raise ValueError(f"{campo} debe ser {tipo} mayor o igual que {minimo}")
    return valor


# ---------- Simulación ----------

def _ejecutar(algoritmo, disco, sentido, parametro):
    peticiones, pc, tp = disco["peticiones"], disco["pc"], disco["tp"]
    if algoritmo == "FIFO":
        return algoritmos.fifo(peticiones, pc)
    if algoritmo == "LIFO":
        return algoritmos.lifo(peticiones, pc)
    if algoritmo == "SSTF":
        return algoritmos.sstf(peticiones, pc, sentido)
    if algoritmo == "SCAN":
        return algoritmos.scan(peticiones, pc, sentido, tp)
    if algoritmo == "CSCAN":
        return algoritmos.cscan(peticiones, pc, sentido, tp)
    if algoritmo == "LOOK":
        return algoritmos.look(peticiones, pc, sentido)
    if algoritmo == "CLOOK":
        return algoritmos.clook(peticiones, pc, sentido)
    if algoritmo == "NSTEP":
        return algoritmos.nstep_scan(peticiones, pc, sentido, tp, parametro)
    if algoritmo == "NSTEPLOOK":
        return algoritmos.nstep_look(peticiones, pc, sentido, parametro)
    if algoritmo == "FLOOK":
        return algoritmos.flook(peticiones, pc, sentido, parametro)
    return algoritmos.fscan(peticiones, pc, sentido, tp, parametro)


def _tiempos(recorrido, disco):
    return calcular_tiempos(
        recorrido, stm=disco["stm"], vr=disco["vr"], tt1s=disco["tt1s"], tb=disco["tb"],
        modelo=disco["modelo"], maximo=disco["tp"], t_recorrido=disco["t_recorrido"],
    )


# ---------- Conversión a JSON ----------

def _pasos_con_contexto(recorrido, peticiones, sentido):
    """Cada paso con lo que había antes de moverse: las peticiones pendientes y el sentido del brazo."""
    pendientes = [p.numero for p in peticiones]
    pasos = []
    for paso in recorrido.pasos:
        pasos.append({
            **_paso_a_dict(paso),
            "pendientes": list(pendientes),
            "sentido": sentido.name if sentido else None,
        })
        if paso.tipo == TipoPaso.ATENCION:
            pendientes.remove(paso.peticion.numero)
        if sentido and paso.tipo != TipoPaso.RETORNO and paso.distancia > 0:
            sentido = Sentido.CRECIENTE if paso.hasta > paso.desde else Sentido.DECRECIENTE
    return pasos


def _paso_a_dict(paso):
    return {
        "tipo": paso.tipo.name,
        "desde": paso.desde,
        "hasta": paso.hasta,
        "numero": paso.peticion.numero if paso.peticion else None,
        "distancia": paso.distancia,
        "sublista": paso.sublista,
    }


def _tiempos_a_dict(t):
    return {
        "peticiones": t.peticiones,
        "cantidad_stm": t.cantidad_stm,
        "stm": t.stm,
        "rr": t.rr,
        "tt1b": t.tt1b,
        "modelo": t.modelo,
        "seek_por_pista": t.seek_por_pista,
        "t_recorrido": t.t_recorrido,
        "st_total": t.st_total,
        "rr_total": t.rr_total,
        "tt_total": t.tt_total,
        "tat": t.tat,
    }
