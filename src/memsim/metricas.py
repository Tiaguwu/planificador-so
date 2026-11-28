from dataclasses import dataclass

from memsim.motor import TipoEvento


@dataclass(frozen=True)
class MetricasTrabajo:
    nombre: str
    retorno: int


@dataclass(frozen=True)
class Metricas:
    trabajos: tuple
    retorno_tanda: int
    retorno_medio: float
    fragmentacion: int


def calcular_metricas(eventos, trabajos, fragmentacion):
    liberacion = {e.trabajo: e.tick for e in eventos if e.tipo == TipoEvento.LIBERACION}
    por_trabajo = tuple(
        MetricasTrabajo(t.nombre, liberacion[t.nombre] - t.arribo) for t in trabajos
    )
    primer_arribo = min(t.arribo for t in trabajos)
    retorno_tanda = max(liberacion.values()) - primer_arribo
    retorno_medio = sum(m.retorno for m in por_trabajo) / len(por_trabajo)
    return Metricas(por_trabajo, retorno_tanda, retorno_medio, fragmentacion)