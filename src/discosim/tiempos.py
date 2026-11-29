from dataclasses import dataclass

from discosim.modelo import TipoPaso


@dataclass(frozen=True)
class Tiempos:
    peticiones: int
    cantidad_stm: int
    stm: float
    rr: float
    tt1b: float

    @property
    def st_total(self):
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


def calcular_tiempos(recorrido, *, stm, vr, tt1s, tb):
    if vr <= 0:
        raise ValueError("vr debe ser mayor que 0")
    if tb < 1:
        raise ValueError("tb debe ser al menos 1")
    return Tiempos(
        peticiones=len(recorrido.orden),
        cantidad_stm=contar_stm(recorrido),
        stm=stm,
        rr=30_000 / vr,
        tt1b=tt1s * tb,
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