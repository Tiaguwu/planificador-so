from dataclasses import asdict

from schedsim.cargador import leer_procesos
from schedsim.metricas import calcular_metricas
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
        "procesos": [{"pid": p.pid, "nombre": p.nombre} for p in procesos],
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


def _leer_procesos(datos):
    texto = datos.get("procesos", "")
    if not isinstance(texto, str):
        raise ValueError("procesos debe ser un texto con una línea por proceso")
    procesos = leer_procesos(texto.splitlines())
    if not procesos:
        raise ValueError("no hay procesos")
    return procesos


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
    return {
        "tick": registro.tick,
        "cpu": registro.cpu.name,
        "pid": registro.pid,
        "tarea": registro.tarea.name if registro.tarea else None,
        "estados": [registro.estados[p.pid].name for p in procesos],
    }