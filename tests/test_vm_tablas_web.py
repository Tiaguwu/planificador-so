"""Web de la traducción con tablas dadas (VM-31): datos como texto, resultado en JSON."""

import json

import pytest

from simuladores.servidor import crear_app
from vmsim.web_tablas import ejemplos_tablas, traducir_tablas

PAGINACION = {"modo": "paginacion", "tamanio_pagina": 1024, "paginas": "5, 2, 7, -",
              "direcciones": "2100, 0x0400, 3500"}
SEGMENTACION = {"modo": "segmentacion",
                "segmentos": "1400, 1000\n6300, 400\n4300, 400\n3200, 1100\n4700, 1000",
                "direcciones": "(2, 53), (3, 852), (0, 1222), (7, 1)"}
# El ejercicio de la práctica (VM-33): 4 | 3 | 9 bits, entradas de 3 y 2 palabras.
SEGMENTADA = {"modo": "segmentada", "bits_segmento": 4, "bits_pagina": 3, "bits_offset": 9,
              "base_segmentos": 1000, "entrada_segmento": 3, "entrada_pagina": 2,
              "segmentos": "10 | 4000 | 6:14",
              "direcciones": "1010110000111010, 0b1010000000000101, 0x3000"}


# ---------- Paginación ----------

def test_paginacion_traduce_cada_direccion_y_es_json():
    r = traducir_tablas(PAGINACION)
    json.dumps(r)
    assert r["bits_desplazamiento"] == 10
    assert r["paginas"] == [5, 2, 7, None]
    assert r["direcciones"][0] == {
        "logica": 2100, "fisica": 7220, "error": None, "motivo": None,
        "segmento": None, "base": None, "limite": None,
        "pagina": 2, "desplazamiento": 52, "marco": 7,
    }
    assert r["direcciones"][1]["fisica"] == 2048            # 0x0400 = 1024 → página 1, marco 2
    assert r["direcciones"][2]["error"] == "PAGINA_NO_PRESENTE"   # 3500 → página 3, marcada con -
    assert "fallo de página" in r["direcciones"][2]["motivo"]
    assert (r["validas"], r["invalidas"]) == (2, 1)


def test_paginacion_calculos_con_los_bits_de_la_direccion():
    r = traducir_tablas({**PAGINACION, "bits_direccion": 16})
    assert r["calculos"] == {
        "bits_direccion": 16, "bits_pagina": 6, "bits_offset": 10, "min_paginas": 1, "max_paginas": 64,
        "tamanio_pagina": 1024, "tamanio_max_programa": 65536, "entradas_tabla": 64,
        "memoria_fisica": None, "bits_fisica": None, "marcos": None, "bits_marco": None, "bits_entrada": None,
    }


def test_paginacion_sin_bits_de_direccion_usa_16():
    assert traducir_tablas(PAGINACION)["calculos"]["bits_direccion"] == 16


@pytest.mark.parametrize("cambio, fragmento", [
    ({"bits_direccion": 10}, "bits de la dirección lógica"),          # no queda ningún bit de página
    ({"bits_direccion": "x"}, "bits de la dirección lógica"),
    ({"direcciones": "2100, 70000"}, "dirección 2"),                  # 70000 no entra en 16 bits
    ({"paginas": ", ".join(["1"] * 65)}, "tabla de páginas"),          # con 6 bits de página hay 64
])
def test_paginacion_bits_invalidos(cambio, fragmento):
    r = traducir_tablas({**PAGINACION, **cambio})
    assert list(r) == ["error"] and fragmento in r["error"]


# ---------- Segmentación ----------

def test_segmentacion_lee_pares_y_la_tabla_por_renglon():
    r = traducir_tablas(SEGMENTACION)
    json.dumps(r)
    assert r["segmentos"][0] == {"segmento": 0, "base": 1400, "limite": 1000}
    d = r["direcciones"]
    assert d[0]["logica"] == [2, 53] and d[0]["fisica"] == 4353
    assert d[1]["fisica"] == 4052
    assert d[2]["error"] == "FUERA_DE_LIMITE"
    assert d[3]["error"] == "SEGMENTO_INEXISTENTE"
    assert (r["validas"], r["invalidas"]) == (2, 2)
    assert "bits_desplazamiento" not in r


def test_segmentacion_acepta_punto_y_coma_y_desplazamiento_en_hexa():
    datos = {**SEGMENTACION, "segmentos": "1400, 1000; 6300, 400", "direcciones": "(1, 0x10)"}
    assert traducir_tablas(datos)["direcciones"][0]["fisica"] == 6316


# ---------- Segmentación paginada (como en la práctica) ----------

def test_segmentada_el_ejercicio_de_la_practica():
    r = traducir_tablas(SEGMENTADA)
    json.dumps(r)
    assert r["formato"] == {"bits_segmento": 4, "bits_pagina": 3, "bits_offset": 9, "bits_total": 16}
    assert r["segmentos"] == [{"segmento": 10, "base_paginas": 4000, "paginas": [{"pagina": 6, "marco": 14}]}]
    assert (r["base_segmentos"], r["entrada_segmento"], r["entrada_pagina"]) == (1000, 3, 2)
    assert r["direcciones"][0] == {
        "logica": 44090, "segmento": 10, "pagina": 6, "offset": 58,
        "entrada_segmento": 1030, "base_paginas": 4000, "entrada_pagina": 4012,
        "marco": 14, "fisica": 7226, "error": None, "motivo": None,
    }
    assert r["direcciones"][1]["error"] == "PAGINA_NO_PRESENTE"       # segmento 10, página 0
    assert r["direcciones"][2]["error"] == "SEGMENTO_INEXISTENTE"     # 0x3000 = 0011 000 000000000: segmento 3
    assert (r["validas"], r["invalidas"]) == (1, 2)


def test_segmentada_calculos_del_programa():
    assert traducir_tablas(SEGMENTADA)["calculos"] == {
        "min_segmentos": 1, "max_segmentos": 16, "min_paginas": 1, "max_paginas": 128,
        "paginas_por_segmento": 8, "tamanio_pagina": 512, "tamanio_max_segmento": 4096,
        "tamanio_max_programa": 65536,
    }


def test_segmentada_ceros_y_unos_del_largo_justo_son_binario():
    # "1010110000111010" tiene 16 cifras de 0 y 1, igual que el formato: se lee en binario.
    # Un número más corto se lee en decimal, como en los otros casos.
    r = traducir_tablas({**SEGMENTADA, "direcciones": "1010110000111010, 1010"})
    assert [d["logica"] for d in r["direcciones"]] == [44090, 1010]


def test_segmentada_entradas_y_base_por_defecto():
    datos = {k: v for k, v in SEGMENTADA.items() if k not in ("base_segmentos", "entrada_segmento", "entrada_pagina")}
    r = traducir_tablas(datos)
    assert (r["base_segmentos"], r["entrada_segmento"], r["entrada_pagina"]) == (1000, 1, 1)
    assert r["direcciones"][0]["entrada_segmento"] == 1010


def test_segmentada_pagina_marcada_con_guion_y_varias_paginas():
    r = traducir_tablas({**SEGMENTADA, "segmentos": "10 | 4000 | 6:14, 0:-\n3 | 4500 | 0:2",
                         "direcciones": "1010110000111010, 0b1010000000000101, 0x3000"})
    assert r["segmentos"][0]["paginas"] == [{"pagina": 6, "marco": 14}, {"pagina": 0, "marco": None}]
    assert r["direcciones"][1]["error"] == "PAGINA_NO_PRESENTE"
    assert r["direcciones"][2]["fisica"] == 2 * 512          # 0x3000: segmento 3, página 0 → marco 2


def test_el_modo_no_distingue_mayusculas():
    assert "error" not in traducir_tablas({**SEGMENTADA, "modo": "Segmentada"})


# ---------- Errores: nombran el campo ----------

@pytest.mark.parametrize("cambio, fragmento", [
    ({"modo": "mixta"}, "modo"),
    ({"tamanio_pagina": 1000}, "tamaño de página"),
    ({"tamanio_pagina": "mil"}, "tamaño de página"),
    ({"paginas": ""}, "tabla de páginas"),
    ({"paginas": "5, x, 7"}, "página 1"),
    ({"direcciones": ""}, "direcciones"),
    ({"direcciones": "2100, 12x"}, "dirección 2"),
])
def test_paginacion_datos_invalidos(cambio, fragmento):
    r = traducir_tablas({**PAGINACION, **cambio})
    assert list(r) == ["error"] and fragmento in r["error"]


@pytest.mark.parametrize("cambio, fragmento", [
    ({"segmentos": ""}, "tabla de segmentos"),
    ({"segmentos": "1400, 1000\n6300"}, "segmento 1"),
    ({"segmentos": "1400, 0"}, "segmento 0"),            # un segmento de 0 bytes no tiene sentido
    ({"direcciones": "(2, 53), 3, 852"}, "dirección 2"),
])
def test_segmentacion_datos_invalidos(cambio, fragmento):
    r = traducir_tablas({**SEGMENTACION, **cambio})
    assert list(r) == ["error"] and fragmento in r["error"]


@pytest.mark.parametrize("cambio, fragmento", [
    ({"bits_segmento": 0}, "bits de segmento"),
    ({"bits_offset": "x"}, "bits de offset"),
    ({"entrada_segmento": 0}, "tabla de segmentos"),
    ({"base_segmentos": -1}, "tabla de segmentos"),
    ({"segmentos": ""}, "tabla de segmentos"),
    ({"segmentos": "10 | 4000"}, "renglón 1"),            # falta la lista de páginas
    ({"segmentos": "10 | 4000 | 6"}, "renglón 1"),        # página sin marco
    ({"segmentos": "16 | 4000 | 6:14"}, "renglón 1"),     # con 4 bits los segmentos van de 0 a 15
    ({"segmentos": "10 | 4000 | 8:14"}, "renglón 1"),     # con 3 bits las páginas van de 0 a 7
    ({"segmentos": "10 | 4000 | 6:14\n10 | 5000 | 1:2"}, "renglón 2"),   # segmento repetido
    ({"direcciones": "0x10000"}, "dirección 1"),          # 17 bits
])
def test_segmentada_datos_invalidos(cambio, fragmento):
    r = traducir_tablas({**SEGMENTADA, **cambio})
    assert list(r) == ["error"] and fragmento in r["error"]


# ---------- Ejemplos ----------

def test_hay_un_ejemplo_por_modo_y_cada_uno_muestra_un_error():
    lista = ejemplos_tablas()
    assert {e["datos"]["modo"] for e in lista} == {"paginacion", "segmentacion", "segmentada"}
    for e in lista:
        r = traducir_tablas(e["datos"])
        assert "error" not in r, e["nombre"]
        assert r["validas"] >= 1 and r["invalidas"] >= 1, e["nombre"]
        assert e["nombre"] and e["conclusion"]


def test_el_ejemplo_segmentado_es_el_ejercicio_de_la_practica():
    e = next(e for e in ejemplos_tablas() if e["datos"]["modo"] == "segmentada")
    r = traducir_tablas(e["datos"])
    assert r["direcciones"][0]["logica"] == 0b1010110000111010
    assert r["direcciones"][0]["fisica"] == 7226
    errores = {d["error"] for d in r["direcciones"]}
    assert {"SEGMENTO_INEXISTENTE", "PAGINA_NO_PRESENTE"} <= errores


# ---------- Servidor ----------

@pytest.fixture
def cliente():
    return crear_app().test_client()


def test_servidor_traduce_con_tablas(cliente):
    r = cliente.post("/memoria-virtual/api/tablas", json=PAGINACION)
    assert r.status_code == 200 and r.get_json()["validas"] == 2
    r = cliente.post("/memoria-virtual/api/tablas", json={"modo": "nada"})
    assert r.status_code == 400 and "modo" in r.get_json()["error"]


def test_servidor_entrega_los_ejemplos_de_tablas(cliente):
    r = cliente.get("/memoria-virtual/api/ejemplos-tablas")
    assert r.status_code == 200 and len(r.get_json()) == 4
