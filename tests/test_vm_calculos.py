"""Cálculos de un programa con paginación (VM-36): salen de los bits de la dirección lógica
y del tamaño de página, como en la segmentación paginada (VM-33)."""

import pytest

from vmsim.calculos import calcular_paginacion


def test_paginacion_16_bits_con_paginas_de_1024():
    c = calcular_paginacion(bits_direccion=16, tamanio_pagina=1024)
    assert (c.bits_pagina, c.bits_offset) == (6, 10)          # 16 = 6 + 10
    assert (c.min_paginas, c.max_paginas) == (1, 64)           # 2^6
    assert c.tamanio_pagina == 1024                            # 2^10
    assert c.tamanio_max_programa == 65536                     # 2^16


def test_con_paginas_mas_grandes_hay_menos_paginas():
    c = calcular_paginacion(bits_direccion=16, tamanio_pagina=4096)
    assert (c.bits_pagina, c.max_paginas) == (4, 16)
    assert c.tamanio_max_programa == 65536                     # el programa máximo no cambia


@pytest.mark.parametrize("bits", [10, 8, 0])
def test_tiene_que_haber_al_menos_un_bit_de_pagina(bits):
    with pytest.raises(ValueError, match="bits de la dirección lógica"):
        calcular_paginacion(bits_direccion=bits, tamanio_pagina=1024)


def test_el_tamanio_de_pagina_tiene_que_ser_potencia_de_2():
    with pytest.raises(ValueError, match="tamaño de página"):
        calcular_paginacion(bits_direccion=16, tamanio_pagina=1000)
