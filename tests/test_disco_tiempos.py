import pytest

from discosim.algoritmos import fifo
from discosim.modelo import Paso, Peticion, Recorrido, TipoPaso
from discosim.tiempos import calcular_tiempos, contar_stm

PISTAS_PARCIAL = [100, 1000, 1050, 200, 2000, 550, 500, 220, 220, 700, 1000]
PARCIAL = [Peticion(i, pista) for i, pista in enumerate(PISTAS_PARCIAL, start=1)]
DISCO_PARCIAL = {"stm": 20, "vr": 10_000, "tt1s": 6 / 64, "tb": 2}


def test_fifo_del_parcial():
    tiempos = calcular_tiempos(fifo(PARCIAL, 320), **DISCO_PARCIAL)

    assert tiempos.peticiones == 11
    assert tiempos.cantidad_stm == 10
    assert tiempos.rr == pytest.approx(3)
    assert tiempos.tt1b == pytest.approx(0.1875)
    assert tiempos.st_total == pytest.approx(200)
    assert tiempos.rr_total == pytest.approx(33)
    assert tiempos.tt_total == pytest.approx(2.0625)
    assert tiempos.tat == pytest.approx(235.0625)


def test_la_misma_pista_seguida_no_suma_stm():
    recorrido = fifo([Peticion(1, 50), Peticion(2, 50), Peticion(3, 50)], 10)

    assert contar_stm(recorrido) == 1


def test_la_ida_al_extremo_se_suma_al_movimiento_siguiente():
    recorrido = Recorrido((
        Paso(TipoPaso.ATENCION, 30, 40, Peticion(1, 40)),
        Paso(TipoPaso.EXTREMO, 40, 100),
        Paso(TipoPaso.ATENCION, 100, 20, Peticion(2, 20)),
    ))

    assert contar_stm(recorrido) == 2


def test_aunque_la_peticion_este_en_el_extremo_hay_un_stm():
    recorrido = Recorrido((
        Paso(TipoPaso.EXTREMO, 50, 0),
        Paso(TipoPaso.ATENCION, 0, 0, Peticion(1, 0)),
    ))

    assert contar_stm(recorrido) == 1


@pytest.mark.parametrize(
    "cambio, se_menciona",
    [({"vr": 0}, "vr"), ({"tb": 0}, "tb")],
)
def test_parametros_invalidos(cambio, se_menciona):
    with pytest.raises(ValueError, match=se_menciona):
        calcular_tiempos(fifo(PARCIAL, 320), **{**DISCO_PARCIAL, **cambio})