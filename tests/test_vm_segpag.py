"""Segmentación paginada como en la práctica (VM-33): dirección partida por anchos de bits,
tablas en memoria con tamaño de entrada y cálculos del programa.

Ejercicio de la práctica: 4 bits de segmento, 3 de página y 9 de offset; dirección
1010110000111010; entradas de la tabla de segmentos de 3 palabras y de la de páginas de 2.
Supuestos (los elige el alumno): tabla de segmentos en 1000, la tabla de páginas del
segmento 10 en 4000 y la página 6 en el marco 14.
"""

import pytest

from vmsim.segpag import Formato, Segmento, Tablas, traducir_segpag
from vmsim.tablas import Motivo

FORMATO = Formato(bits_segmento=4, bits_pagina=3, bits_offset=9)
DIRECCION = 0b1010110000111010          # = 44090
TABLAS = Tablas(base_segmentos=1000, entrada_segmento=3, entrada_pagina=2,
                segmentos={10: Segmento(base_paginas=4000, marcos={6: 14})})


# ---------- Partir la dirección por anchos de bits ----------

def test_partir_la_direccion_del_ejercicio():
    assert FORMATO.partir(DIRECCION) == (10, 6, 58)      # 1010 | 110 | 000111010


def test_el_formato_suma_los_bits():
    assert FORMATO.bits_total == 16


def test_una_direccion_con_mas_bits_que_el_formato_se_rechaza():
    with pytest.raises(ValueError, match="dirección"):
        FORMATO.partir(2 ** 16)


@pytest.mark.parametrize("bits", [(0, 3, 9), (4, 0, 9), (4, 3, 0), (-1, 3, 9)])
def test_cada_parte_tiene_al_menos_un_bit(bits):
    with pytest.raises(ValueError, match="bits"):
        Formato(*bits)


# ---------- Recorrer las tablas en memoria ----------

def test_traduccion_del_ejercicio():
    r = traducir_segpag(DIRECCION, FORMATO, TABLAS)
    assert (r.segmento, r.pagina, r.offset) == (10, 6, 58)
    assert r.entrada_segmento == 1000 + 10 * 3 == 1030
    assert r.base_paginas == 4000
    assert r.entrada_pagina == 4000 + 6 * 2 == 4012
    assert r.marco == 14
    assert r.fisica == 14 * 512 + 58 == 7226
    assert r.valida and r.error is None


def test_la_fisica_es_el_marco_yuxtapuesto_con_el_offset():
    r = traducir_segpag(DIRECCION, FORMATO, TABLAS)
    assert r.fisica == (14 << 9) | 58
    assert format(r.fisica, "b") == "1110" + "000111010"


def test_con_entradas_de_una_palabra_cambian_las_entradas_pero_no_la_fisica():
    tablas = Tablas(base_segmentos=1000, entrada_segmento=1, entrada_pagina=1, segmentos=TABLAS.segmentos)
    r = traducir_segpag(DIRECCION, FORMATO, tablas)
    assert (r.entrada_segmento, r.entrada_pagina) == (1010, 4006)
    assert r.fisica == 7226


def test_segmento_no_cargado():
    r = traducir_segpag(0b0011000000000000, FORMATO, TABLAS)     # segmento 3
    assert r.error is Motivo.SEGMENTO_INEXISTENTE
    assert r.entrada_segmento == 1009                            # dónde se buscó
    assert r.base_paginas is None and r.entrada_pagina is None and r.fisica is None


@pytest.mark.parametrize("marcos", [{}, {6: None}])
def test_pagina_no_cargada(marcos):
    tablas = Tablas(base_segmentos=1000, entrada_segmento=3, entrada_pagina=2,
                    segmentos={10: Segmento(base_paginas=4000, marcos=marcos)})
    r = traducir_segpag(DIRECCION, FORMATO, tablas)
    assert r.error is Motivo.PAGINA_NO_PRESENTE
    assert r.entrada_pagina == 4012
    assert r.marco is None and r.fisica is None


@pytest.mark.parametrize("campo", ["base_segmentos", "entrada_segmento", "entrada_pagina"])
def test_tablas_invalidas(campo):
    datos = dict(base_segmentos=1000, entrada_segmento=3, entrada_pagina=2, segmentos={})
    datos[campo] = 0 if campo != "base_segmentos" else -1
    with pytest.raises(ValueError):
        Tablas(**datos)


# ---------- Cálculos del programa (puntos a, b, c y d) ----------

def test_calculos_del_ejercicio():
    c = FORMATO.calculos
    assert (c.min_segmentos, c.max_segmentos) == (1, 16)            # 2^4
    assert (c.min_paginas, c.max_paginas) == (1, 128)               # 2^4 · 2^3
    assert c.paginas_por_segmento == 8                              # 2^3
    assert c.tamanio_pagina == 512                                  # 2^9
    assert c.tamanio_max_segmento == 4096                           # 2^3 · 2^9
    assert c.tamanio_max_programa == 65536                          # 2^16
