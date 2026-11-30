import pytest

from discosim.algoritmos import look, sstf
from discosim.modelo import Peticion, Sentido
from discosim.tiempos import calcular_tiempos

PISTAS_PARCIAL = [100, 1000, 1050, 200, 2000, 550, 500, 220, 220, 700, 1000]
PARCIAL = [Peticion(i, pista) for i, pista in enumerate(PISTAS_PARCIAL, start=1)]
DISCO_PARCIAL = {"stm": 20, "vr": 10_000, "tt1s": 6 / 64, "tb": 2}


def test_seek_por_pista_sale_del_stm():
    tiempos = calcular_tiempos(sstf(PARCIAL, 320, Sentido.CRECIENTE), **DISCO_PARCIAL,
                               modelo="proporcional", maximo=2000)

    # STM = 20 ms equivale a recorrer 2000 / 3 pistas: 0,03 ms por pista
    assert tiempos.seek_por_pista == pytest.approx(0.03)


def test_con_seek_proporcional_la_distancia_importa():
    tiempos_sstf = calcular_tiempos(sstf(PARCIAL, 320, Sentido.CRECIENTE), **DISCO_PARCIAL,
                                    modelo="proporcional", maximo=2000)
    tiempos_look = calcular_tiempos(look(PARCIAL, 320, Sentido.CRECIENTE), **DISCO_PARCIAL,
                                    modelo="proporcional", maximo=2000)

    assert tiempos_sstf.st_total == pytest.approx(2120 * 0.03)
    assert tiempos_sstf.tat == pytest.approx(63.6 + 35.0625)
    assert tiempos_look.tat == pytest.approx(3580 * 0.03 + 35.0625)
    assert tiempos_sstf.tat < tiempos_look.tat


def test_con_el_modelo_de_la_consigna_empatan():
    tiempos_sstf = calcular_tiempos(sstf(PARCIAL, 320, Sentido.CRECIENTE), **DISCO_PARCIAL)
    tiempos_look = calcular_tiempos(look(PARCIAL, 320, Sentido.CRECIENTE), **DISCO_PARCIAL)

    assert tiempos_sstf.tat == pytest.approx(tiempos_look.tat)


@pytest.mark.parametrize(
    "extra, se_menciona",
    [({"modelo": "otro"}, "modelo"), ({"modelo": "proporcional"}, "total de pistas")],
)
def test_errores_del_modelo(extra, se_menciona):
    with pytest.raises(ValueError, match=se_menciona):
        calcular_tiempos(sstf(PARCIAL, 320, Sentido.CRECIENTE), **DISCO_PARCIAL, **extra)