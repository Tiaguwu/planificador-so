from abc import ABC, abstractmethod
from collections import deque


class Planificador(ABC):

    @abstractmethod
    def agregar_listo(self, proceso):
        ...

    @abstractmethod
    def elegir_proximo(self):
        ...

    @abstractmethod
    def debe_desalojar(self, corriendo, ticks_en_cpu):
        ...


class FCFS(Planificador):
    def __init__(self):
        self._cola = deque()
    
    def agregar_listo(self, proceso):
        self._cola.append(proceso)

    def elegir_proximo(self):
        if not self._cola:
            return None
        return self._cola.popleft()

    def debe_desalojar(self, corriendo, ticks_en_cpu):
        return False