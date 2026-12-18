"""Segmentación y paginación con la dirección en binario (VM-40): TP 4, ejercicios 13 y 14.

Ej. 13: traducir 0001010010111010
  a) paginación con páginas de 256 direcciones; supuesto: el marco es el número de página
     corrido 2 bits (4 veces más chico): página 00010100 = 20 -> marco 5.
  b) segmentación simple con segmentos de hasta 1 K y la base del segmento en 1001110000000000.
Ej. 14: segmentación simple con la tabla (660, 248), (1752, 422), (222, 198), (996, 604).
"""

import pytest

from vmsim.web_tablas import ejemplos_tablas, traducir_tablas
from simuladores.servidor import crear_app

DIRECCION = "0001010010111010"

SEG_BITS = {"modo": "segmentacion", "bits_direccion": 16, "bits_offset": 10,
            "segmentos": "5: 0b1001110000000000", "direcciones": DIRECCION}
TP4_EJ14 = {"modo": "segmentacion", "segmentos": "660, 248\n1752, 422\n222, 198\n996, 604",
            "direcciones": "(0, 198), (2, 156), (1, 530), (3, 444), (0, 222)"}


# ---------- Ej. 13 b: segmentación con la dirección partida por bits ----------

def test_tp4_ej13b():
    r = traducir_tablas(SEG_BITS)
    assert r["formato"] == {"bits_direccion": 16, "bits_segmento": 6, "bits_offset": 10}
    d = r["direcciones"][0]
    assert d["logica"] == 0b0001010010111010
    assert (d["segmento"], d["desplazamiento"]) == (5, 186)          # 000101 | 0010111010
    assert (d["base"], d["limite"]) == (39936, 1024)                 # sin límite, el máximo: 2^10
    assert d["fisica"] == 39936 + 186 == 0b1001110010111010          # 40122


def test_con_bits_el_limite_puede_darse():
    r = traducir_tablas({**SEG_BITS, "segmentos": "5: 0b1001110000000000, 100"})
    assert r["direcciones"][0]["error"] == "FUERA_DE_LIMITE"         # 186 >= 100


def test_con_bits_un_segmento_que_no_esta():
    r = traducir_tablas({**SEG_BITS, "direcciones": "0000110000000000"})   # segmento 3
    assert r["direcciones"][0]["error"] == "SEGMENTO_INEXISTENTE"


def test_sin_bits_sigue_con_pares():
    assert traducir_tablas(TP4_EJ14)["formato"] is None


@pytest.mark.parametrize("cambio, fragmento", [
    ({"bits_offset": 16}, "bits del desplazamiento"),                # no queda ningún bit de segmento
    ({"bits_offset": 0}, "bits del desplazamiento"),
    ({"direcciones": "0x10000"}, "dirección 1"),                      # 17 bits
    ({"segmentos": "64: 100"}, "renglón 1"),                          # con 6 bits los segmentos van de 0 a 63
    ({"segmentos": "5: 100, 2000"}, "renglón 1"),                     # el límite no puede pasar de 2^10
    ({"segmentos": "5: 100\n5: 200"}, "renglón 2"),                   # segmento repetido
])
def test_errores_con_bits(cambio, fragmento):
    r = traducir_tablas({**SEG_BITS, **cambio})
    assert list(r) == ["error"] and fragmento in r["error"]


def test_sin_bits_un_renglon_sin_limite_es_error():
    r = traducir_tablas({**TP4_EJ14, "segmentos": "660"})
    assert list(r) == ["error"] and "renglón 1" in r["error"]


# ---------- Ej. 14: segmentación simple con pares ----------

def test_tp4_ej14():
    d = traducir_tablas(TP4_EJ14)["direcciones"]
    assert [x["fisica"] for x in d] == [858, 378, None, 1440, 882]
    assert d[2]["error"] == "FUERA_DE_LIMITE"                         # 530 >= 422: fallo de segmento


def test_los_renglones_pueden_decir_su_numero():
    r = traducir_tablas({**TP4_EJ14, "segmentos": "3: 996, 604\n0: 660, 248", "direcciones": "(3, 444), (1, 0)"})
    assert r["segmentos"] == [{"segmento": 3, "base": 996, "limite": 604}, {"segmento": 0, "base": 660, "limite": 248}]
    assert r["direcciones"][0]["fisica"] == 1440
    assert r["direcciones"][1]["error"] == "SEGMENTO_INEXISTENTE"


# ---------- Ej. 13 a: paginación con la dirección en binario y la tabla con solo la entrada que importa ----------

PAG_13A = {"modo": "paginacion", "tamanio_pagina": 256, "bits_direccion": 16, "paginas": "20:5",
           "direcciones": DIRECCION}


def test_tp4_ej13a():
    d = traducir_tablas(PAG_13A)["direcciones"][0]
    assert (d["pagina"], d["desplazamiento"], d["marco"]) == (20, 186, 5)   # 00010100 | 10111010
    assert d["fisica"] == 5 * 256 + 186 == 0b0000010110111010               # 1466


def test_paginacion_tabla_con_pares_y_guion():
    r = traducir_tablas({**PAG_13A, "paginas": "20:5, 3:-", "direcciones": "0x0300, 0x1400"})
    assert r["paginas"] == [None, None, None, None, None, None, None, None, None, None,
                            None, None, None, None, None, None, None, None, None, None, 5]
    assert r["direcciones"][0]["error"] == "PAGINA_NO_PRESENTE"
    assert r["direcciones"][1]["fisica"] == 5 * 256


@pytest.mark.parametrize("paginas, fragmento", [
    ("20:5, 7", "tabla de páginas"),             # no se mezclan las dos formas
    ("20:5, 20:6", "página 20"),                 # página repetida
])
def test_paginacion_tabla_con_pares_invalida(paginas, fragmento):
    r = traducir_tablas({**PAG_13A, "paginas": paginas})
    assert list(r) == ["error"] and fragmento in r["error"]


# ---------- Ejemplos ----------

def test_hay_un_ejemplo_del_tp4_ej14():
    e = next(e for e in ejemplos_tablas() if "14" in e["nombre"])
    assert [x["fisica"] for x in traducir_tablas(e["datos"])["direcciones"]] == [858, 378, None, 1440, 882]


def test_el_servidor_entrega_todos_los_ejemplos():
    r = crear_app().test_client().get("/memoria-virtual/api/ejemplos-tablas")
    assert len(r.get_json()) == len(ejemplos_tablas()) == 4
