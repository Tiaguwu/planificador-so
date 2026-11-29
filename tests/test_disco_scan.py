import pytest

from discosim.algoritmos import clook, cscan, look, scan
from discosim.modelo import Paso, Peticion, Sentido, TipoPaso
from discosim.tiempos import calcular_tiempos, contar_stm

PISTAS_PARCIAL = [100, 1000, 1050, 200, 2000, 550, 500, 220, 220, 700, 1000]
PARCIAL = [Peticion(i, pista) for i, pista in enumerate(PISTAS_PARCIAL, start=1)]
DISCO_PARCIAL = {"stm": 20, "vr": 10_000, "tt1s": 6 / 64, "tb": 2}

CHICO = [Peticion(1, 60), Peticion(2, 20), Peticion(3, 30)]   # brazo en 50, disco de 0 a 100


def atencion(desde, pista, numero):
    """Paso de atención de la petición 'numero' (en 'pista'), desde 'desde'."""
    return Paso(TipoPaso.ATENCION, desde, pista, Peticion(numero, pista))


def test_look_del_parcial():
    recorrido = look(PARCIAL, 320, Sentido.CRECIENTE)

    assert [p.pista for p in recorrido.orden] == [500, 550, 700, 1000, 1000, 1050, 2000, 220, 220, 200, 100]
    assert recorrido.distancia_total == 3580
    assert calcular_tiempos(recorrido, **DISCO_PARCIAL).tat == pytest.approx(215.0625)


def test_scan_no_va_al_extremo_si_la_ultima_peticion_ya_esta_ahi():
    # en el parcial la 2000 es a la vez una petición y el extremo
    assert scan(PARCIAL, 320, Sentido.CRECIENTE, 2000) == look(PARCIAL, 320, Sentido.CRECIENTE)


def test_scan_llega_al_extremo_antes_de_volver():
    recorrido = scan(CHICO, 50, Sentido.CRECIENTE, 100)

    assert recorrido.pasos == (
        atencion(50, 60, 1),
        Paso(TipoPaso.EXTREMO, 60, 100),
        atencion(100, 30, 3),
        atencion(30, 20, 2),
    )
    assert recorrido.distancia_total == 10 + 40 + 70 + 10


def test_scan_bajando_llega_a_cero():
    recorrido = scan(CHICO, 50, Sentido.DECRECIENTE, 100)

    assert [p.pista for p in recorrido.orden] == [30, 20, 60]
    assert recorrido.pasos[2] == Paso(TipoPaso.EXTREMO, 20, 0)
    assert recorrido.distancia_total == 20 + 10 + 20 + 60


def test_scan_sin_peticiones_del_otro_lado_no_va_al_extremo():
    recorrido = scan([Peticion(1, 60), Peticion(2, 70)], 50, Sentido.CRECIENTE, 100)

    assert all(p.tipo == TipoPaso.ATENCION for p in recorrido.pasos)
    assert recorrido.distancia_total == 20


def test_look_da_la_vuelta_en_la_ultima_peticion():
    recorrido = look(CHICO, 50, Sentido.CRECIENTE)

    assert recorrido.pasos == (atencion(50, 60, 1), atencion(60, 30, 3), atencion(30, 20, 2))
    assert recorrido.distancia_total == 10 + 30 + 10


def test_cscan_va_al_extremo_y_salta_al_otro():
    recorrido = cscan(CHICO, 50, Sentido.CRECIENTE, 100)

    assert recorrido.pasos == (
        atencion(50, 60, 1),
        Paso(TipoPaso.EXTREMO, 60, 100),
        Paso(TipoPaso.RETORNO, 100, 0),
        atencion(0, 20, 2),
        atencion(20, 30, 3),
    )
    assert recorrido.distancia_total == 10 + 40 + 100 + 20 + 10
    assert contar_stm(recorrido) == 3


def test_clook_salta_a_la_peticion_mas_lejana_del_otro_lado():
    recorrido = clook(CHICO, 50, Sentido.CRECIENTE)

    assert recorrido.pasos == (
        atencion(50, 60, 1),
        Paso(TipoPaso.RETORNO, 60, 20),
        atencion(20, 20, 2),
        atencion(20, 30, 3),
    )
    assert recorrido.distancia_total == 10 + 40 + 0 + 10
    assert contar_stm(recorrido) == 3


def test_cscan_bajando_salta_al_maximo():
    recorrido = cscan(CHICO, 50, Sentido.DECRECIENTE, 100)

    assert [p.pista for p in recorrido.orden] == [30, 20, 60]
    assert Paso(TipoPaso.RETORNO, 0, 100) in recorrido.pasos