from dataclasses import asdict

import re

from memsim.cargador import leer_trabajos
from memsim.fijas import MotorFijo, TablaFija
from memsim.ejemplos import EJEMPLOS
from memsim.metricas import calcular_metricas
from memsim.motor import Motor
from memsim.programa import ESTRATEGIAS, crear_estrategia
from memsim.trabajo import Trabajo


def simular(datos):
    try:
        tipo = _leer_tipo(datos)
        trabajos, memoria, estrategia, tiempos, particiones = _leer_datos(datos, con_estrategia=True, tipo=tipo)
        motor = _crear_motor(tipo, trabajos, estrategia, memoria, tiempos, particiones)
    except ValueError as error:
        return {"error": str(error)}

    eventos = motor.ejecutar()
    metricas = calcular_metricas(eventos, trabajos, motor.fragmentacion)
    interna = getattr(motor, "fragmentacion_interna", 0)

    return {
        "tipo": tipo,
        "memoria": memoria,
        "particiones": _tabla_a_lista(TablaFija(particiones).particiones) if tipo == "fija" else None,
        "trabajos": [_trabajo_a_dict(t) for t in trabajos],
        "eventos": [_evento_a_dict(e) for e in eventos],
        "historial": [_registro_a_dict(r, trabajos) for r in motor.historial],
        "metricas": asdict(metricas),
        "fragmentacion_interna": interna,
        "fragmentacion_total": metricas.fragmentacion + interna,
    }


def comparar(datos):
    try:
        tipo = _leer_tipo(datos)
        trabajos, memoria, _, tiempos, particiones = _leer_datos(datos, con_estrategia=False, tipo=tipo)
        motores = {letra: _crear_motor(tipo, trabajos, letra, memoria, tiempos, particiones) for letra in ESTRATEGIAS}
    except ValueError as error:
        return {"error": str(error)}

    comparacion = []
    for letra, nombre in ESTRATEGIAS.items():
        motor = motores[letra]
        eventos = motor.ejecutar()
        m = calcular_metricas(eventos, trabajos, motor.fragmentacion)
        interna = getattr(motor, "fragmentacion_interna", 0)
        comparacion.append({
            "estrategia": letra,
            "nombre": nombre,
            "retorno_tanda": m.retorno_tanda,
            "retorno_medio": m.retorno_medio,
            "fragmentacion": m.fragmentacion,
            "fragmentacion_interna": interna,
            "fragmentacion_total": m.fragmentacion + interna,
        })
    return {"comparacion": comparacion}


def _crear_motor(tipo, trabajos, estrategia, memoria, tiempos, particiones):
    if tipo == "fija":
        return MotorFijo(trabajos, crear_estrategia(estrategia), particiones, **tiempos)
    return Motor(trabajos, crear_estrategia(estrategia), memoria, **tiempos)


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

def _leer_tipo(datos):
    tipo = datos.get("tipo", "dinamica") or "dinamica"
    if tipo not in ("dinamica", "fija"):
        raise ValueError("tipo debe ser 'dinamica' o 'fija'")
    return tipo


def _leer_datos(datos, con_estrategia, tipo="dinamica"):
    estrategia = None
    if con_estrategia:
        estrategia = datos.get("estrategia")
        if estrategia not in ESTRATEGIAS:
            raise ValueError("estrategia debe ser una de: " + ", ".join(ESTRATEGIAS))
    tiempos = {campo: _leer_entero(datos, campo, 0) for campo in ("seleccion", "carga", "liberacion")}
    trabajos = _leer_trabajos(datos)
    if tipo == "fija":
        particiones = _leer_particiones(datos.get("particiones", ""))
        tabla = TablaFija(particiones)
        mas_grande = max(trabajos, key=lambda t: t.memoria)
        if mas_grande.memoria > tabla.mas_grande:
            raise ValueError(f"trabajos: el trabajo {mas_grande.nombre} pide {mas_grande.memoria} y la partición más grande es de {tabla.mas_grande}")
        return trabajos, tabla.fin, estrategia, tiempos, particiones
    memoria = _leer_entero(datos, "memoria", 1)
    mas_grande = max(trabajos, key=lambda t: t.memoria)
    if mas_grande.memoria > memoria:
        raise ValueError(f"memoria: el trabajo {mas_grande.nombre} pide {mas_grande.memoria} y la memoria es de {memoria}")
    return trabajos, memoria, estrategia, tiempos, None


def _leer_particiones(texto):
    """ME-30: una partición por renglón, 'tamaño' o 'tamaño, dirección de comienzo'."""
    renglones = [r.strip() for r in re.split(r"[\n;]", str(texto)) if r.strip()]
    if not renglones:
        raise ValueError("particiones: escribí una partición por renglón (tamaño, dirección de comienzo)")
    particiones = []
    for numero, renglon in enumerate(renglones, start=1):
        partes = [p for p in re.split(r"[,\s]+", renglon) if p]
        if len(partes) not in (1, 2) or not all(p.isdigit() for p in partes):
            raise ValueError(f"partición {numero}: escribí el tamaño y, si querés, la dirección de comienzo (ej.: 30, 40)")
        particiones.append((int(partes[0]), int(partes[1]) if len(partes) == 2 else None))
    return particiones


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
