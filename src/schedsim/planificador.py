from abc import ABC, abstractmethod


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