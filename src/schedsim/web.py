from dataclasses import asdict

from schedsim.cargador import leer_procesos
from schedsim.metricas import calcular_metricas
from schedsim.process import Proceso, TipoRafaga
from schedsim.motor import Motor
from schedsim.programa import POLITICAS, crear_planificador
from schedsim.salidas import describir_evento


def simular(datos):
    try:
        politica = _leer_politica(datos)
        tip, tfp, tcp = _leer_tiempos(datos)
        quantum = _leer_entero(datos, "quantum", 1) if politica == "c" else None
        procesos = _leer_procesos(datos)
    except ValueError as error:
        return {"error": str(error)}

    motor = Motor(procesos, crear_planificador(politica, quantum), tip=tip, tfp=tfp, tcp=tcp)
    eventos = motor.ejecutar()
    metricas = calcular_metricas(eventos, procesos, tip=tip, tfp=tfp, tcp=tcp)
    nombres = {p.pid: p.nombre for p in procesos}

    return {
        "procesos": [{"pid": p.pid, **_proceso_a_dict(p)} for p in procesos],
        "eventos": [_evento_a_dict(e, nombres[e.pid]) for e in eventos],
        "historial": [_registro_a_dict(r, procesos) for r in motor.historial],
        "metricas": asdict(metricas),
    }


def comparar(datos):
    try:
        tip, tfp, tcp = _leer_tiempos(datos)
        quantum = _leer_entero(datos, "quantum", 1)
        _leer_procesos(datos)
    except ValueError as error:
        return {"error": str(error)}

    comparacion = []
    for letra, nombre in POLITICAS.items():
        procesos = _leer_procesos(datos)
        planificador = crear_planificador(letra, quantum)
        eventos = Motor(procesos, planificador, tip=tip, tfp=tfp, tcp=tcp).ejecutar()
        m = calcular_metricas(eventos, procesos, tip=tip, tfp=tfp, tcp=tcp)
        comparacion.append({
            "politica": letra,
            "nombre": nombre,
            "retorno_tanda": m.retorno_tanda,
            "retorno_medio": m.retorno_medio,
            "cpu_desocupada": m.cpu_desocupada,
            "cpu_so": m.cpu_so,
            "cpu_procesos": m.cpu_procesos,
        })
    return {"comparacion": comparacion}


def texto_a_lista(datos):
    try:
        procesos = _leer_procesos(datos)
    except ValueError as error:
        return {"error": str(error)}
    return {"procesos": [_proceso_a_dict(p) for p in procesos]}


def _leer_procesos(datos):
    entrada = datos.get("procesos", "")
    if isinstance(entrada, str):
        procesos = leer_procesos(entrada.splitlines())
    elif isinstance(entrada, list):
        procesos = _procesos_de_lista(entrada)
    else:
        raise ValueError("procesos debe ser un texto o una lista de procesos")
    if not procesos:
        raise ValueError("no hay procesos")
    return procesos


def _procesos_de_lista(lista):
    procesos = []
    nombres = set()
    for numero, item in enumerate(lista, start=1):
        if not isinstance(item, dict) or not isinstance(item.get("rafagas"), list):
            raise ValueError(f"proceso {numero}: debe tener nombre, arribo, prioridad y una lista de ráfagas")
        duraciones = item["rafagas"]
        rafagas = [
            (TipoRafaga.CPU if i % 2 == 0 else TipoRafaga.IO, duracion)
            for i, duracion in enumerate(duraciones)
        ]
        try:
            proceso = Proceso(
                pid=numero,
                nombre=item.get("nombre"),
                tiempo_llegada=item.get("arribo"),
                prioridad=item.get("prioridad"),
                rafagas=rafagas,
            )
        except ValueError as error:
            raise ValueError(f"proceso {numero}: {error}") from None
        if proceso.nombre in nombres:
            raise ValueError(f"proceso {numero}: el nombre {proceso.nombre} está repetido")
        nombres.add(proceso.nombre)
        procesos.append(proceso)
    return procesos


def _proceso_a_dict(proceso):
    return {
        "nombre": proceso.nombre,
        "arribo": proceso.tiempo_llegada,
        "prioridad": proceso.prioridad,
        "rafagas": [r.duracion for r in proceso.rafagas],
    }


def _leer_politica(datos):
    politica = datos.get("politica")
    if politica not in POLITICAS:
        raise ValueError("politica debe ser una de: " + ", ".join(POLITICAS))
    return politica


def _leer_tiempos(datos):
    return (
        _leer_entero(datos, "tip", 0),
        _leer_entero(datos, "tfp", 0),
        _leer_entero(datos, "tcp", 0),
    )


def _leer_entero(datos, campo, minimo):
    valor = datos.get(campo)
    if isinstance(valor, bool) or not isinstance(valor, int) or valor < minimo:
        raise ValueError(f"{campo} debe ser un entero mayor o igual que {minimo}")
    return valor


def _evento_a_dict(evento, nombre):
    return {
        "tick": evento.tick,
        "tipo": evento.tipo.name,
        "causa": evento.causa.name if evento.causa else None,
        "pid": evento.pid,
        "nombre": nombre,
        "texto": describir_evento(evento, nombre),
    }


def _registro_a_dict(registro, procesos):
    nombres = {p.pid: p.nombre for p in procesos}
    return {
        "tick": registro.tick,
        "cpu": registro.cpu.name,
        "pid": registro.pid,
        "tarea": registro.tarea.name if registro.tarea else None,
        "estados": [registro.estados[p.pid].name for p in procesos],
        "cola": [nombres[pid] for pid in registro.cola],
        "restantes": [registro.restantes[p.pid] for p in procesos],
        "rafaga": [registro.rafagas[p.pid] for p in procesos],
        "ticks_en_cpu": registro.ticks_en_cpu,
    }


# ---------- Predicción de ráfagas por envejecimiento (W18) ----------

def predecir_rafaga(datos):
    """medidas: '40, 20, 40, 15'; a: '1/2', '0,5' o 0.5; inicial: opcional."""
    from schedsim.envejecimiento import predecir
    import re as _re

    def numero(texto, nombre):
        texto = str(texto).strip().replace(",", ".")
        fraccion = _re.fullmatch(r"(\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)", texto)
        try:
            if fraccion:
                return float(fraccion.group(1)) / float(fraccion.group(2))
            return float(texto)
        except (ValueError, ZeroDivisionError):
            raise ValueError(f"{nombre}: '{texto}' no es un número") from None

    try:
        partes = [p for p in _re.split(r"[,;\s]+", str(datos.get("medidas", "")).strip()) if p]
        if not partes:
            raise ValueError("medidas: escribí las ráfagas medidas, de la más vieja a la más reciente")
        medidas = [numero(p, f"medida {i}") for i, p in enumerate(partes, start=1)]
        a = numero(datos.get("a", ""), "a")
        inicial = datos.get("inicial")
        inicial = None if inicial in (None, "") else numero(inicial, "estimación inicial")
        p = predecir(medidas, a, inicial)
    except ValueError as error:
        return {"error": str(error)}
    return {"medidas": list(p.medidas), "a": p.a, "inicial": p.inicial, "estimaciones": list(p.estimaciones),
            "pesos": list(p.pesos), "peso_inicial": p.peso_inicial, "prediccion": p.prediccion}
