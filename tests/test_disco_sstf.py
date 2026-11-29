import pytest

from discosim.algoritmos import sstf
from discosim.modelo import Peticion, Sentido
from discosim.tiempos import calcular_tiempos

PISTAS_PARCIAL = [100, 1000, 1050, 200, 2000, 550, 500, 220, 220, 700, 1000]
PARCIAL = [Peticion(i, pista) for i, pista in enumerate(PISTAS_PARCIAL, start=1)]
DISCO_PARCIAL = {"stm": 20, "vr": 10_000, "tt1s": 6 / 64, "tb": 2}


def test_sstf_del_parcial():
    recorrido = sstf(PARCIAL, 320, Sentido.CRECIENTE)

    assert [p.pista for p in recorrido.orden] == [220, 220, 200, 100, 500, 550, 700, 1000, 1000, 1050, 2000]
    assert [p.distancia for p in recorrido.pasos] == [100, 0, 20, 100, 400, 50, 150, 300, 0, 50, 950]
    assert recorrido.distancia_total == 2120


def test_sstf_del_parcial_tiempos():
    tiempos = calcular_tiempos(sstf(PARCIAL, 320, Sentido.CRECIENTE), **DISCO_PARCIAL)

    assert tiempos.cantidad_stm == 9
    assert tiempos.tat == pytest.approx(215.0625)


@pytest.mark.parametrize(
    "sentido, primera",
    [(Sentido.CRECIENTE, 60), (Sentido.DECRECIENTE, 40)],
)
def test_empate_gana_la_del_sentido_actual(sentido, primera):
    recorrido = sstf([Peticion(1, 40), Peticion(2, 60)], 50, sentido)

    assert recorrido.orden[0].pista == primera


def test_el_sentido_cambia_al_moverse():
    # de 50 va a 48 (baja); desde 48, 43 y 53 están a 5: gana 43 porque ahora baja
    peticiones = [Peticion(1, 48), Peticion(2, 43), Peticion(3, 53)]

    recorrido = sstf(peticiones, 50, Sentido.CRECIENTE)

    assert [p.pista for p in recorrido.orden] == [48, 43, 53]


def test_misma_pista_en_orden_de_la_cadena():
    recorrido = sstf([Peticion(1, 70), Peticion(2, 30), Peticion(3, 70)], 60, Sentido.CRECIENTE)

    assert [p.numero for p in recorrido.orden] == [1, 3, 2]