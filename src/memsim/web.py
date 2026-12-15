from dataclasses import asdict

from memsim.cargador import leer_trabajos
from memsim.ejemplos import EJEMPLOS
from memsim.metricas import calcular_metricas
from memsim.motor import Motor
from memsim.programa import ESTRATEGIAS, crear_estrategia
from memsim.salidas import describir_evento
from memsim.trabajo import Trabajo


def simular(datos):
    try:
        trabajos, memoria, estrategia, tiempos = _leer_datos(datos, con_estrategia=True)
    except ValueError as error:
        return {"error": str(error)}

    motor = Motor(trabajos, crear_estrategia(estrategia), memoria, **tiempos)
    eventos = motor.ejecutar()
    metricas = calcular_metricas(eventos, trabajos, motor.fragmentacion)

    return {
        "memoria": memoria,
        "trabajos": [_trabajo_a_dict(t) for t in trabajos],
        "eventos": [_evento_a_dict(e) for e in eventos],
        "historial": [_registro_a_dict(r, trabajos) for r in motor.historial],
        "metricas": asdict(metricas),
    }


def comparar(datos):
    try:
        trabajos, memoria, _, tiempos = _leer_datos(datos, con_estrategia=False)
    except ValueError as error:
        return {"error": str(error)}

    comparacion = []
    for letra, nombre in ESTRATEGIAS.items():
        motor = Motor(trabajos, crear_estrategia(letra), memoria, **tiempos)
        eventos = motor.ejecutar()
        m = calcular_metricas(eventos, trabajos, motor.fragmentacion)
        comparacion.append({
            "estrategia": letra,
            "nombre": nombre,
            "retorno_tanda": m.retorno_tanda,
            "retorno_medio": m.retorno_medio,
            "fragmentacion": m.fragmentacion,
        })
    return {"comparacion": comparacion}


def ejemplos():
    """Las tandas de ejemplo para la página, con el nombre visible de la estrategia ganadora."""
    return [{**e, "ganadora": ESTRATEGIAS[e["ganadora"]]} for e in EJEMPLOS]


def texto_a_lista(datos):
    try:
        trabajos = _leer_trabajos(datos)
    except ValueError as error:
        return {"error": str(error)}
    return {"trabajos": [_trabajo_a_dict(t) for t in trabajos]}


# ---------- Lectura de datos ----------

def _leer_datos(datos, con_estrategia):
    estrategia = None
    if con_estrategia:
        estrategia = datos.get("estrategia")
        if estrategia not in ESTRATEGIAS:
            raise ValueError("estrategia debe ser una de: " + ", ".join(ESTRATEGIAS))
    tiempos = {campo: _leer_entero(datos, campo, 0) for campo in ("seleccion", "carga", "liberacion")}
    memoria = _leer_entero(datos, "memoria", 1)
    trabajos = _leer_trabajos(datos)
    mas_grande = max(trabajos, key=lambda t: t.memoria)
    if mas_grande.memoria > memoria:
        raise ValueError(f"memoria: el trabajo {mas_grande.nombre} pide {mas_grande.memoria} y la memoria es de {memoria}")
    return trabajos, memoria, estrategia, tiempos


def _leer_trabajos(datos):
    entrada = datos.get("trabajos", "")
    if isinstance(entrada, str):
        trabajos = leer_trabajos(entrada.splitlines())
    elif isinstance(entrada, list):
        trabajos = _trabajos_de_lista(entrada)
    else:
        raise ValueError("trabajos debe ser un texto o una lista de trabajos")
    if not trabajos:
        raise ValueError("no hay trabajos")
    return trabajos


def _trabajos_de_lista(lista):
    trabajos = []
    nombres = set()
    for numero, item in enumerate(lista, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"trabajo {numero}: debe tener nombre, arribo, duracion y memoria")
        try:
            trabajo = Trabajo(item.get("nombre"), item.get("arribo"), item.get("duracion"), item.get("memoria"))
        except ValueError as error:
            raise ValueError(f"trabajo {numero}: {error}") from None
        if trabajo.nombre in nombres:
            raise ValueError(f"trabajo {numero}: el nombre {trabajo.nombre} está repetido")
        nombres.add(trabajo.nombre)
        trabajos.append(trabajo)
    return trabajos


def _leer_entero(datos, campo, minimo):
    valor = datos.get(campo)
    if isinstance(valor, bool) or not isinstance(valor, int) or valor < minimo:
        raise ValueError(f"{campo} debe ser un entero mayor o igual que {minimo}")
    return valor


# ---------- Conversión a JSON ----------

def _trabajo_a_dict(trabajo):
    return asdict(trabajo)


def _tabla_a_lista(tabla):
    return [
        {"id": p.id, "inicio": p.inicio, "tamanio": p.tamanio, "trabajo": p.trabajo}
        for p in tabla
    ]


def _evento_a_dict(evento):
    return {
        "tick": evento.tick,
        "tipo": evento.tipo.name,
        "trabajo": evento.trabajo,
        "particion": evento.particion,
        "texto": describir_evento(evento, evento.trabajo),
        "tabla": _tabla_a_lista(evento.tabla) if evento.tabla is not None else None,
        "huecos": _tabla_a_lista(evento.huecos) if evento.huecos is not None else None,
    }


def _registro_a_dict(registro, trabajos):
    return {
        "tick": registro.tick,
        "tarea": registro.tarea.name if registro.tarea else None,
        "trabajo_tarea": registro.trabajo_tarea,
        "estados": [registro.estados[t.nombre].name for t in trabajos],
        "tabla": _tabla_a_lista(registro.tabla),
        "cola": list(registro.cola),
        "restantes": [registro.restantes.get(t.nombre) for t in trabajos],
    }
