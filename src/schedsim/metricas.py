from dataclasses import dataclass

from schedsim.eventos import TipoEvento

ENTRADAS_A_LISTOS = {
    TipoEvento.ADMITIR,
    TipoEvento.OCURRE_EVENTO,
    TipoEvento.TIEMPO_AGOTADO,
}


@dataclass(frozen=True)
class MetricasProceso:
    nombre: str
    retorno: int
    retorno_normalizado: float
    tiempo_listo: int


@dataclass(frozen=True)
class Metricas:
    procesos: tuple
    retorno_tanda: int
    retorno_medio: float
    cpu_desocupada: int
    cpu_so: int
    cpu_procesos: int


def calcular_metricas(eventos, procesos, *, tip, tfp, tcp):
    por_proceso = tuple(_metricas_del_proceso(p, eventos) for p in procesos)

    primer_arribo = min(e.tick for e in eventos if e.tipo == TipoEvento.ARRIBO)
    ultimo_fin = max(e.tick for e in eventos if e.tipo == TipoEvento.FIN_PROCESO)
    retorno_tanda = ultimo_fin - primer_arribo
    retorno_medio = sum(m.retorno for m in por_proceso) / len(por_proceso)

    cpu_so = (
        tip * _contar(eventos, TipoEvento.ARRIBO)
        + tcp * _contar(eventos, TipoEvento.DESPACHAR)
        + tfp * _contar(eventos, TipoEvento.LIBERAR)
    )
    cpu_procesos = sum(p.tiempo_cpu_total for p in procesos)
    cpu_desocupada = retorno_tanda - cpu_so - cpu_procesos

    return Metricas(
        procesos=por_proceso,
        retorno_tanda=retorno_tanda,
        retorno_medio=retorno_medio,
        cpu_desocupada=cpu_desocupada,
        cpu_so=cpu_so,
        cpu_procesos=cpu_procesos,
    )


def _metricas_del_proceso(proceso, eventos):
    propios = [e for e in eventos if e.pid == proceso.pid]
    fin = next(e.tick for e in propios if e.tipo == TipoEvento.FIN_PROCESO)
    retorno = fin - proceso.tiempo_llegada

    tiempo_listo = 0
    entro_a_listos = None
    for e in propios:
        if e.tipo in ENTRADAS_A_LISTOS:
            entro_a_listos = e.tick
        elif e.tipo == TipoEvento.DESPACHAR:
            tiempo_listo += e.tick - entro_a_listos
    
    return MetricasProceso(
        nombre=proceso.nombre,
        retorno=retorno,
        retorno_normalizado=retorno / proceso.tiempo_cpu_total,
        tiempo_listo=tiempo_listo,
    )


def _contar(eventos, tipo):
    return sum(1 for e in eventos if e.tipo == tipo)