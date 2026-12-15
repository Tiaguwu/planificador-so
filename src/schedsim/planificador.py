from abc import ABC, abstractmethod
from collections import deque

from schedsim.eventos import Causa

class Planificador(ABC):
    @abstractmethod
    def agregar_listo(self, proceso): ...
    @abstractmethod
    def elegir_proximo(self): ...
    @abstractmethod
    def debe_desalojar(self, corriendo, ticks_en_cpu): ...

class FCFS(Planificador):
    def __init__(self):
        self._cola = deque()
    @property
    def listos(self):
        return tuple(self._cola)
    def agregar_listo(self, proceso):
        self._cola.append(proceso)
    def elegir_proximo(self):
        if not self._cola:
            return None
        return self._cola.popleft()
    def debe_desalojar(self, corriendo, ticks_en_cpu):
        return None


class RoundRobin(FCFS):
    def __init__(self, quantum):
        super().__init__()
        if not (isinstance(quantum, int) and quantum >= 1):
            raise ValueError("El quantum debe ser un entero mayor o igual que 1")
        self.quantum = quantum

    def debe_desalojar(self, corriendo, ticks_en_cpu):
        if ticks_en_cpu >= self.quantum:
            return Causa.QUANTUM
        return None


class PorCriterio(Planificador):
    def __init__(self):
        self._cola = []

    @property
    def listos(self):
        """En orden de llegada a listos; el criterio se aplica al elegir."""
        return tuple(self._cola)

    def agregar_listo(self, proceso):
        self._cola.append(proceso)

    def elegir_proximo(self):
        if not self._cola:
            return None
        elegido = min(self._cola, key=self._criterio)
        self._cola.remove(elegido)
        return elegido

    @abstractmethod
    def _criterio(self, proceso):
        ...

    def debe_desalojar(self, corriendo, ticks_en_cpu):
        return None


class ApropiativoPorCriterio(PorCriterio):
    def debe_desalojar(self, corriendo, ticks_en_cpu):
        if not self._cola:
            return None
        mejor = min(self._cola, key=self._criterio)
        if self._criterio(mejor) < self._criterio(corriendo):
            return Causa.APROPIACION
        return None


class SPN(PorCriterio):
    def _criterio(self, proceso):
        return (proceso.rafaga_actual.duracion, -proceso.prioridad)


class SRTN(ApropiativoPorCriterio):
    def _criterio(self, proceso):
        return (proceso.restante, -proceso.prioridad)


class Prioridad(ApropiativoPorCriterio):
    def _criterio(self, proceso):
        return -proceso.prioridad
