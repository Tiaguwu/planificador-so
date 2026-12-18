from dataclasses import dataclass

from discosim.modelo import TipoPaso


MODELOS = ("promedio", "proporcional", "recorrido")


@dataclass(frozen=True)
class Tiempos:
    peticiones: int
    cantidad_stm: int
    stm: float
    rr: float
    tt1b: float
    modelo: str = "promedio"
    distancia: int = 0
    seek_por_pista: float | None = None
    t_recorrido: float | None = None      # modelo "recorrido": lo que tarda el brazo en cruzar todo el disco

    @property
    def st_total(self):
        if self.modelo in ("proporcional", "recorrido"):
            return self.distancia * self.seek_por_pista
        return self.cantidad_stm * self.stm

    @property
    def rr_total(self):
        return self.peticiones * self.rr

    @property
    def tt_total(self):
        return self.peticiones * self.tt1b

    @property
    def tat(self):
        return self.st_total + self.rr_total + self.tt_total


def calcular_tiempos(recorrido, *, stm, vr, tt1s, tb, modelo="promedio", maximo=None, t_recorrido=None):
    if vr <= 0:
        raise ValueError("vr debe ser mayor que 0")
    if tb < 1:
        raise ValueError("tb debe ser al menos 1")
    if modelo not in MODELOS:
        raise ValueError("modelo debe ser 'promedio', 'proporcional' o 'recorrido'")
    seek_por_pista = None
    if modelo in ("proporcional", "recorrido"):
        if not maximo or maximo < 1:
            raise ValueError(f"el modelo {modelo} necesita el total de pistas (maximo)")
    if modelo == "proporcional":
        # un seek medio equivale a recorrer un tercio del disco
        seek_por_pista = 3 * stm / maximo
    elif modelo == "recorrido":
        # DI-26: el seek es proporcional al tiempo de cruzar todo el disco (TP 7, ej. 7)
        if t_recorrido is None or t_recorrido <= 0:
            raise ValueError("el modelo recorrido necesita el tiempo de recorrido completo (mayor que 0)")
        seek_por_pista = t_recorrido / maximo
    return Tiempos(
        peticiones=len(recorrido.orden),
        cantidad_stm=contar_stm(recorrido),
        stm=stm,
        rr=30_000 / vr,
        tt1b=tt1s * tb,
        modelo=modelo,
        distancia=recorrido.distancia_total,
        seek_por_pista=seek_por_pista,
        t_recorrido=t_recorrido if modelo == "recorrido" else None,
    )


def contar_stm(recorrido):
    cantidad = 0
    movimiento = 0
    for paso in recorrido.pasos:
        movimiento += paso.distancia
        if paso.tipo == TipoPaso.ATENCION:
            if movimiento > 0:
                cantidad += 1
            movimiento = 0
    return cantidad