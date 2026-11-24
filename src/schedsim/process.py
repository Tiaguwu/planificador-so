from dataclasses import dataclass
from enum import Enum, auto


class TipoRafaga(Enum):
    CPU = auto()
    IO = auto()


class EstadoProceso(Enum):
    NUEVO = auto()
    LISTO = auto()
    EJECUNTANDO = auto()
    BLOQUEADO = auto()
    TERMINADO = auto()


@dataclass(frozen=True)
class Rafaga:
    tipo: TipoRafaga
    duracion: int


class Proceso:
    def __init__(self, *, pid, rafagas, tiempo_llegada=0, prioridad=0):
        self.pid = pid
        self.tiempo_llegada = tiempo_llegada
        self.prioridad = prioridad
        self.rafagas = tuple(Rafaga(tipo, duracion) for tipo, duracion in rafagas)
        self.estado = EstadoProceso.NUEVO
        self._indice = 0
        self.restante = self.rafagas[0].duracion

    @property
    def rafaga_actual(self):
        return self.rafagas[self._indice]


    @property 
    def tiempo_cpu_total(self):
        total = 0
        for rafaga in self.rafagas:
            if rafaga.tipo == TipoRafaga.CPU:
                total = total + rafaga.duracion
        return total

    def consumir_tick(self):
        self.restante -= 1
