from dataclasses import dataclass
from enum import Enum, auto


class TipoRafaga(Enum):
    CPU = auto()
    IO = auto()


class EstadoProceso(Enum):
    NUEVO = auto()
    LISTO = auto()
    EJECUTANDO = auto()
    BLOQUEADO = auto()
    TERMINADO = auto()


class ResultadoTick(Enum):
    SIGUE = auto()
    PIDE_ES = auto()
    ES_COMPLETADA = auto()
    TERMINADO = auto()


class ProcesoTerminadoError(RuntimeError):
    pass


class TransicionInvalidaError(RuntimeError):
    pass


TRANSICIONES_VALIDAS = {
    (EstadoProceso.NUEVO, EstadoProceso.LISTO),
    (EstadoProceso.LISTO, EstadoProceso.EJECUTANDO),
    (EstadoProceso.EJECUTANDO, EstadoProceso.LISTO),
    (EstadoProceso.EJECUTANDO, EstadoProceso.BLOQUEADO),
    (EstadoProceso.BLOQUEADO, EstadoProceso.LISTO),
    (EstadoProceso.EJECUTANDO, EstadoProceso.TERMINADO),
}


@dataclass(frozen=True)
class Rafaga:
    tipo: TipoRafaga
    duracion: int


class Proceso:
    def __init__(self, *, pid, rafagas, tiempo_llegada=0, prioridad=1, nombre=None):
        if not rafagas:
            raise ValueError("La lista de ráfagas no puede estar vacía")
        for r in rafagas:
            if not (isinstance(r, tuple) and len(r) == 2):
                raise ValueError("Cada ráfaga debe ser una tupla (tipo, duración)")
            tipo, duracion = r
            if not isinstance(duracion, (int, float)):
                raise ValueError("La duración de la ráfaga no es número")
            if not isinstance(duracion, int) or duracion <= 0:
                raise ValueError("La duracion tiene que ser un numero entero mayor que 0")
        if rafagas[0][0] == TipoRafaga.IO:
            raise ValueError("El proceso debe empezar con una ráfaga de CPU")
        if rafagas[-1][0] == TipoRafaga.IO:
            raise ValueError("El proceso debe terminar con una ráfaga de CPU")
        if not isinstance(pid, int) or pid < 1:
            raise ValueError("pid debe ser un entero mayor o igual que 1")
        if not isinstance(tiempo_llegada, int) or tiempo_llegada < 0:
            raise ValueError("tiempo_llegada debe ser un entero mayor o igual que 0")
        if not (isinstance(prioridad, int) and 1 <= prioridad <= 100):
            raise ValueError("prioridad debe ser un entero entre 1 y 100")
        if nombre is not None and (not isinstance(nombre, str) or nombre.strip() == ""):
            raise ValueError("El nombre debe ser un texto no vacío")
        self.pid = pid
        self.tiempo_llegada = tiempo_llegada
        self.prioridad = prioridad
        self.rafagas = tuple(Rafaga(t, d) for t, d in rafagas)
        self.estado = EstadoProceso.NUEVO
        self._indice = 0
        self.restante = self.rafagas[0].duracion
        self.nombre = nombre if nombre is not None else f"P{pid}"

    @property
    def rafaga_actual(self):
        return self.rafagas[self._indice]

    @property
    def indice_rafaga(self):
        return self._indice

    def cambiar_estado(self, nuevo):
        if (self.estado, nuevo) not in TRANSICIONES_VALIDAS:
            raise TransicionInvalidaError(
                f"{self.nombre}: transición inválida {self.estado.name} → {nuevo.name}"
            )
        self.estado = nuevo

    @property
    def tiempo_cpu_total(self):
        return sum(r.duracion for r in self.rafagas if r.tipo == TipoRafaga.CPU)

    @property
    def terminado(self):
        return self._indice == len(self.rafagas) - 1 and self.restante == 0

    def consumir_tick(self):
        if self.terminado:
            raise ProcesoTerminadoError("ya terminó")
        self.restante -= 1
        if self.restante == 0:
            if self.terminado:
                return ResultadoTick.TERMINADO
            tipo_terminado = self.rafaga_actual.tipo
            self._indice += 1
            self.restante = self.rafaga_actual.duracion
            if tipo_terminado == TipoRafaga.CPU:
                return ResultadoTick.PIDE_ES
            else:
                return ResultadoTick.ES_COMPLETADA
        return ResultadoTick.SIGUE
