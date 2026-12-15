import pytest

from vmsim.direcciones import Direccion, bits_desplazamiento, fisica, leer_direcciones, traducir


def test_traducir_parte_la_direccion_en_pagina_y_desplazamiento():
    assert traducir(3500, 1024) == (3, 428)
    assert traducir(1023, 1024) == (0, 1023)
    assert traducir(1024, 1024) == (1, 0)


def test_direccion_fisica_es_marco_por_tamanio_mas_desplazamiento():
    assert fisica(7, 428, 1024) == 7596


def test_el_desplazamiento_son_los_bits_de_abajo():
    assert bits_desplazamiento(1024) == 10
    assert bits_desplazamiento(4096) == 12
    pagina, desplazamiento = traducir(3500, 1024)
    assert 3500 >> 10 == pagina and 3500 & 0b1111111111 == desplazamiento


def test_leer_direcciones_en_decimal_hexa_y_binario():
    assert leer_direcciones("3500, 0x0DAC, 0b110110101100") == [Direccion(3500)] * 3


def test_leer_direcciones_con_escritura():
    assert leer_direcciones("3500w, 0x10W") == [Direccion(3500, True), Direccion(16, True)]


def test_leer_direcciones_con_error_dice_cual():
    with pytest.raises(ValueError, match="dirección 2"):
        leer_direcciones("3500, 12x")


@pytest.mark.parametrize("tamanio", [0, 1000, -4])
def test_el_tamanio_de_pagina_tiene_que_ser_potencia_de_2(tamanio):
    with pytest.raises(ValueError, match="tamaño de página"):
        traducir(3500, tamanio)