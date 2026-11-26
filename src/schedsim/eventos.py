from dataclasses import dataclass
from enum import Enum, auto

class TipoEvento(Enum):
    ARRIBO = auto()
    ADMITIR = auto()
    DESPACHAR = auto()
    TIEMPO_AGOTADO = auto()
    ESPERAR_EVENTO = auto()
    OCURRE_EVENTO = auto()
    ATENCION_INTERRUPCION_ES = auto() 
    LIBERAR = auto()
    FIN_PROCESO = auto()

class Causa(Enum):
    QUANTUM = auto()
    APROPIACION = auto()

@dataclass(frozen=True)
class Evento:
    tick: int
    tipo: TipoEvento
    pid: int
    causa: Causa | None = None

    def __post_init__(self):
        if self.tipo == TipoEvento.TIEMPO_AGOTADO and self.causa is None:
            raise ValueError("El tiempo agotado necesita una causa")
        if self.tipo != TipoEvento.TIEMPO_AGOTADO and self.causa is not None:
            raise ValueError("Solamente el tiempo agotado lleva causa")