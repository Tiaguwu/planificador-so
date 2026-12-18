import pytest

from vmsim.algoritmos import fifo
from vmsim.modelo import Referencia, leer_referencias

SILBERSCHATZ = "7,0,1,2,0,3,0,4,2,3,0,3,2,1,2,0,1,7,0,1"
BELADY = "1,2,3,4,1,2,5,1,2,3,4,5"


def test_fifo_silberschatz_con_3_marcos():
    resultado = fifo(leer_referencias(SILBERSCHATZ), 3)

    assert resultado.fallos == 15
    assert resultado.reemplazos == 12


def test_fifo_fotos_de_los_primeros_pasos():
    resultado = fifo(leer_referencias(SILBERSCHATZ), 3)

    fotos = [(p.marcos, p.fallo, p.victima) for p in resultado.pasos[:6]]
    assert fotos == [
        ((7, None, None), True, None),
        ((7, 0, None), True, None),
        ((7, 0, 1), True, None),
        ((2, 0, 1), True, 7),
        ((2, 0, 1), False, None),
        ((2, 3, 1), True, 0),
    ]


def test_anomalia_de_belady_con_fifo():
    referencias = leer_referencias(BELADY)

    assert fifo(referencias, 3).fallos == 9
    assert fifo(referencias, 4).fallos == 10


def test_expulsar_una_pagina_modificada_la_escribe_en_disco():
    resultado = fifo(leer_referencias("1w, 2, 3"), 1)

    assert [p.a_disco for p in resultado.pasos] == [False, True, False]
    assert resultado.escrituras == 1


def test_leer_referencias():
    assert leer_referencias("3, 5w") == [Referencia(3), Referencia(5, True)]


def test_leer_referencias_con_error_dice_cual():
    with pytest.raises(ValueError, match="referencia 2"):
        leer_referencias("3, 3x")      # "x" sola es la página X (VM-38)


@pytest.mark.parametrize("referencias, marcos", [("1, 2", 0), ("", 3)])
def test_datos_invalidos(referencias, marcos):
    with pytest.raises(ValueError):
        fifo(leer_referencias(referencias) if referencias else [], marcos)