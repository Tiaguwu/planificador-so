from abc import ABC, abstractmethod


class Estrategia(ABC):
    @abstractmethod
    def elegir(self, particiones, tamanio):
        """Devuelve el id de la partición libre elegida, o None si ninguna alcanza."""


class PorCriterio(Estrategia):
    def elegir(self, particiones, tamanio):
        candidatas = [p for p in particiones if p.libre and p.tamanio >= tamanio]
        if not candidatas:
            return None
        return min(candidatas, key=self._criterio).id

    @abstractmethod
    def _criterio(self, particion):
        ...


class FirstFit(PorCriterio):
    def _criterio(self, particion):
        return particion.inicio


class BestFit(PorCriterio):
    def _criterio(self, particion):
        return (particion.tamanio, particion.inicio)


class WorstFit(PorCriterio):
    def _criterio(self, particion):
        return (-particion.tamanio, particion.inicio)


class NextFit(Estrategia):
    def __init__(self):
        self._ultima_direccion = None

    def elegir(self, particiones, tamanio):
        desde = self._indice_siguiente(particiones)
        orden = particiones[desde:] + particiones[:desde]
        for p in orden:
            if p.libre and p.tamanio >= tamanio:
                self._ultima_direccion = p.inicio
                return p.id
        return None

    def _indice_siguiente(self, particiones):
        if self._ultima_direccion is None:
            return 0
        for i, p in enumerate(particiones):
            if p.inicio <= self._ultima_direccion < p.inicio + p.tamanio:
                return (i + 1) % len(particiones)
        return 0