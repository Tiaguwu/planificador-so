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