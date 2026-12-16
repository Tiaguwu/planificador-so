"""Traducción con tablas dadas (VM-29): paginación, segmentación y segmentación paginada."""

import pytest

from vmsim.tablas import (
    Motivo,
    traducir_paginacion,
    traducir_segmentacion,
    traducir_segmentada_paginada,
)

# Páginas de 1024 bytes: el desplazamiento son los 10 bits de abajo.
TABLA_PAGINAS = {0: 5, 1: 2, 2: 7}

# Tabla de segmentos de Silberschatz (figura de segmentación): segmento -> (base, límite).
TABLA_SEGMENTOS = {0: (1400, 1000), 1: (6300, 400), 2: (4300, 400), 3: (3200, 1100), 4: (4700, 1000)}

# Segmentación paginada: segmento -> (límite en bytes, tabla de páginas del segmento).
TABLA_SEG_PAG = {
    0: (3000, {0: 4, 1: 9, 2: 1}),
    1: (1024, {0: None}),           # la única página del segmento 1 no está en memoria
}


# ---------- Paginación: se yuxtapone el marco con el desplazamiento ----------

def test_paginacion_parte_la_direccion_y_busca_el_marco():
    t = traducir_paginacion(2100, 1024, TABLA_PAGINAS)
    assert (t.pagina, t.desplazamiento, t.marco) == (2, 52, 7)
    assert t.fisica == 7 * 1024 + 52 == 7220
    assert t.valida and t.error is None


def test_paginacion_yuxtapone_marco_y_desplazamiento():
    # Los 10 bits de abajo pasan iguales; arriba, el número de página se cambia por el de marco.
    t = traducir_paginacion(2100, 1024, TABLA_PAGINAS)
    assert t.fisica == (t.marco << 10) | t.desplazamiento
    assert t.fisica & 0b1111111111 == 2100 & 0b1111111111


@pytest.mark.parametrize("logica, fisica", [(0, 5120), (1023, 6143), (1024, 2048)])
def test_paginacion_bordes_de_pagina(logica, fisica):
    assert traducir_paginacion(logica, 1024, TABLA_PAGINAS).fisica == fisica


def test_paginacion_pagina_no_presente():
    t = traducir_paginacion(1500, 1024, {0: 5, 1: None})
    assert (t.pagina, t.desplazamiento) == (1, 476)
    assert t.error is Motivo.PAGINA_NO_PRESENTE
    assert t.fisica is None and t.marco is None and not t.valida


def test_paginacion_pagina_fuera_de_la_tabla_tampoco_esta_presente():
    assert traducir_paginacion(5000, 1024, TABLA_PAGINAS).error is Motivo.PAGINA_NO_PRESENTE


def test_paginacion_tamanio_que_no_es_potencia_de_2():
    with pytest.raises(ValueError, match="tamaño de página"):
        traducir_paginacion(2100, 1000, TABLA_PAGINAS)


# ---------- Segmentación: se suma la base, después de controlar el límite ----------

@pytest.mark.parametrize("segmento, desplazamiento, fisica", [(2, 53, 4353), (3, 852, 4052)])
def test_segmentacion_suma_la_base(segmento, desplazamiento, fisica):
    t = traducir_segmentacion(segmento, desplazamiento, TABLA_SEGMENTOS)
    assert t.fisica == fisica
    assert (t.base, t.limite) == TABLA_SEGMENTOS[segmento]
    assert t.valida


def test_segmentacion_fuera_del_limite_es_error_de_direccionamiento():
    t = traducir_segmentacion(0, 1222, TABLA_SEGMENTOS)      # el segmento 0 mide 1000
    assert t.error is Motivo.FUERA_DE_LIMITE
    assert t.fisica is None and (t.base, t.limite) == (1400, 1000)


def test_segmentacion_el_limite_es_el_primer_desplazamiento_invalido():
    assert traducir_segmentacion(1, 399, TABLA_SEGMENTOS).fisica == 6699
    assert traducir_segmentacion(1, 400, TABLA_SEGMENTOS).error is Motivo.FUERA_DE_LIMITE


def test_segmentacion_segmento_inexistente():
    t = traducir_segmentacion(5, 10, TABLA_SEGMENTOS)
    assert t.error is Motivo.SEGMENTO_INEXISTENTE
    assert t.base is None and t.fisica is None


# ---------- Segmentación paginada: límite, partir el desplazamiento, yuxtaponer ----------

def test_segmentada_paginada_parte_el_desplazamiento_y_yuxtapone():
    t = traducir_segmentada_paginada(0, 2100, 1024, TABLA_SEG_PAG)
    assert (t.pagina, t.desplazamiento, t.marco) == (2, 52, 1)
    assert t.fisica == 1 * 1024 + 52 == 1076
    assert t.limite == 3000 and t.valida


def test_segmentada_paginada_controla_el_limite_antes_que_la_pagina():
    # 3000 caería en la página 2, que existe, pero el segmento mide 3000 bytes.
    t = traducir_segmentada_paginada(0, 3000, 1024, TABLA_SEG_PAG)
    assert t.error is Motivo.FUERA_DE_LIMITE
    assert t.pagina is None and t.fisica is None


def test_segmentada_paginada_pagina_no_presente():
    t = traducir_segmentada_paginada(1, 10, 1024, TABLA_SEG_PAG)
    assert (t.pagina, t.desplazamiento) == (0, 10)
    assert t.error is Motivo.PAGINA_NO_PRESENTE


def test_segmentada_paginada_segmento_inexistente():
    assert traducir_segmentada_paginada(2, 0, 1024, TABLA_SEG_PAG).error is Motivo.SEGMENTO_INEXISTENTE
