from dataclasses import dataclass
from enum import Enum, auto


class Sentido(Enum):
    CRECIENTE = auto()
    DECRECIENTE = auto()


class TipoPaso(Enum):
    ATENCION = auto()   # el brazo va a una pista y atiende una petición
    EXTREMO = auto()    # SCAN / C-SCAN llegan al extremo sin atender
    RETORNO = auto()    # C-SCAN / C-LOOK saltan al otro lado sin atender


@dataclass(frozen=True)
class Peticion:
    numero: int
    pista: int


@dataclass(frozen=True)
class Paso:
    tipo: TipoPaso
    desde: int
    hasta: int
    peticion: Peticion | None = None
    sublista: int | None = None

    @property
    def distancia(self):
        return abs(self.hasta - self.desde)


@dataclass(frozen=True)
class Recorrido:
    pasos: tuple
    sublistas: tuple = ()

    @property
    def distancia_total(self):
        return sum(p.distancia for p in self.pasos)

    @property
    def orden(self):
        return [p.peticion for p in self.pasos if p.tipo == TipoPaso.ATENCION]