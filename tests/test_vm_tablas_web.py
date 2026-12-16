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
SEGMENTADA = {"modo": "segmentada", "tamanio_pagina": 1024,
              "segmentos": "3000 | 4, 9, 1\n1024 | -",
              "direcciones": "(0, 2100), (0, 3000), (1, 10)"}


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


# ---------- Segmentación ----------

def test_segmentacion_lee_pares_y_la_tabla_por_renglon():
    r = traducir_tablas(SEGMENTACION)
    json.dumps(r)
    assert r["segmentos"][0] == {"base": 1400, "limite": 1000}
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


# ---------- Segmentación paginada ----------

def test_segmentada_paginada_cada_segmento_con_su_tabla():
    r = traducir_tablas(SEGMENTADA)
    json.dumps(r)
    assert r["segmentos"] == [{"limite": 3000, "paginas": [4, 9, 1]}, {"limite": 1024, "paginas": [None]}]
    d = r["direcciones"]
    assert (d[0]["pagina"], d[0]["desplazamiento"], d[0]["marco"], d[0]["fisica"]) == (2, 52, 1, 1076)
    assert d[1]["error"] == "FUERA_DE_LIMITE"
    assert d[2]["error"] == "PAGINA_NO_PRESENTE"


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
    ({"segmentos": "3000 4, 9, 1"}, "segmento 0"),       # falta la barra entre límite y páginas
    ({"segmentos": "3000 | 4, z"}, "segmento 0"),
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


def test_el_ejemplo_segmentado_muestra_los_tres_motivos():
    e = next(e for e in ejemplos_tablas() if e["datos"]["modo"] == "segmentada")
    errores = {d["error"] for d in traducir_tablas(e["datos"])["direcciones"]}
    assert {"SEGMENTO_INEXISTENTE", "FUERA_DE_LIMITE", "PAGINA_NO_PRESENTE"} <= errores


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
    assert r.status_code == 200 and len(r.get_json()) == 3
