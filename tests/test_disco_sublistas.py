import pytest

from discosim.algoritmos import fscan, nstep_scan
from discosim.modelo import Paso, Peticion, Sentido, TipoPaso
from discosim.tiempos import calcular_tiempos

PISTAS_PARCIAL = [100, 1000, 1050, 200, 2000, 550, 500, 220, 220, 700, 1000]
PARCIAL = [Peticion(i, pista) for i, pista in enumerate(PISTAS_PARCIAL, start=1)]
DISCO_PARCIAL = {"stm": 20, "vr": 10_000, "tt1s": 6 / 64, "tb": 2}


def pistas(sublistas):
    return [[p.pista for p in sublista] for sublista in sublistas]


def test_nstep_arma_sublistas_de_n_en_el_orden_de_la_cadena():
    recorrido = nstep_scan(PARCIAL, 320, Sentido.CRECIENTE, 2000, 5)

    assert pistas(recorrido.sublistas) == [
        [100, 1000, 1050, 200, 2000],
        [550, 500, 220, 220, 700],
        [1000],
    ]


def test_nstep_del_parcial():
    recorrido = nstep_scan(PARCIAL, 320, Sentido.CRECIENTE, 2000, 5)

    assert [p.pista for p in recorrido.orden] == [1000, 1050, 2000, 200, 100, 220, 220, 500, 550, 700, 1000]
    # la sublista 2 empieza bajando (como terminó la 1): llega al extremo 0 y sube
    assert Paso(TipoPaso.EXTREMO, 100, 0, sublista=2) in recorrido.pasos
    assert recorrido.distancia_total == 3580 + 800 + 300
    tiempos = calcular_tiempos(recorrido, **DISCO_PARCIAL)
    assert tiempos.cantidad_stm == 10
    assert tiempos.tat == pytest.approx(235.0625)


def test_cada_paso_sabe_de_que_sublista_es():
    recorrido = nstep_scan(PARCIAL, 320, Sentido.CRECIENTE, 2000, 5)

    assert [p.sublista for p in recorrido.pasos if p.tipo == TipoPaso.ATENCION] == [1] * 5 + [2] * 5 + [3]


def test_fscan_del_parcial():
    recorrido = fscan(PARCIAL, 320, Sentido.CRECIENTE, 2000, 6)

    assert pistas(recorrido.sublistas) == [
        [100, 1000, 1050, 200, 2000, 550],
        [500, 220, 220, 700, 1000],
    ]
    assert [p.pista for p in recorrido.orden] == [550, 1000, 1050, 2000, 200, 100, 220, 220, 500, 700, 1000]
    assert recorrido.distancia_total == 3580 + 1100
    assert calcular_tiempos(recorrido, **DISCO_PARCIAL).tat == pytest.approx(235.0625)


def test_fscan_con_todas_en_la_primera_lista_es_scan():
    recorrido = fscan(PARCIAL, 320, Sentido.CRECIENTE, 2000, len(PARCIAL))

    assert len(recorrido.sublistas) == 1


@pytest.mark.parametrize("n", [0, -1, 2.5])
def test_nstep_con_n_invalido(n):
    with pytest.raises(ValueError, match="n debe ser"):
        nstep_scan(PARCIAL, 320, Sentido.CRECIENTE, 2000, n)


@pytest.mark.parametrize("k", [0, 12])
def test_fscan_con_k_invalido(k):
    with pytest.raises(ValueError, match="k debe ser"):
        fscan(PARCIAL, 320, Sentido.CRECIENTE, 2000, k)