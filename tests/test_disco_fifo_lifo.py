from discosim.algoritmos import fifo, lifo
from discosim.modelo import Paso, Peticion, TipoPaso

PISTAS_PARCIAL = [100, 1000, 1050, 200, 2000, 550, 500, 220, 220, 700, 1000]
PARCIAL = [Peticion(i, pista) for i, pista in enumerate(PISTAS_PARCIAL, start=1)]


def test_un_paso_calcula_su_distancia():
    assert Paso(TipoPaso.ATENCION, 320, 100, Peticion(1, 100)).distancia == 220
    assert Paso(TipoPaso.ATENCION, 100, 1000, Peticion(2, 1000)).distancia == 900


def test_fifo_atiende_en_el_orden_de_la_cadena():
    recorrido = fifo(PARCIAL, 320)

    assert [p.numero for p in recorrido.orden] == list(range(1, 12))
    assert [p.distancia for p in recorrido.pasos] == [220, 900, 50, 850, 1800, 1450, 50, 280, 0, 480, 300]
    assert recorrido.distancia_total == 6380


def test_lifo_atiende_en_orden_inverso():
    recorrido = lifo(PARCIAL, 320)

    assert [p.numero for p in recorrido.orden] == list(range(11, 0, -1))
    assert recorrido.pasos[0] == Paso(TipoPaso.ATENCION, 320, 1000, Peticion(11, 1000))
    assert [p.distancia for p in recorrido.pasos] == [680, 300, 480, 0, 280, 50, 1450, 1800, 850, 50, 900]
    assert recorrido.distancia_total == 6840