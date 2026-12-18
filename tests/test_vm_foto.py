"""Elegir la víctima a partir de una foto de la tabla de páginas (VM-42): TP 5, ejercicio 2.

    PÁGINA  CARGADA  ULT. REF.  R  M
      0       126      279      0  0
      1       230      260      1  0
      2       120      272      1  1
      3       160      280      1  1

NRU: clase = 2R + M (0-0, 0-1, 1-0, 1-1); sale una de la clase más baja y, si hay
varias, la más vieja (la cargada antes). Acá: la 0 es la única de clase 0.
FIFO: la cargada antes (la 2, en 120). LRU: la usada hace más tiempo (la 1, en 260).
Segunda oportunidad: en orden de carga (2, 0, 3, 1); la 2 tiene R = 1, se le borra
y sigue; la 0 tiene R = 0 y sale.
"""

import pytest

from simuladores.servidor import crear_app
from vmsim.foto import PaginaFoto, elegir_victimas, leer_foto, victima_desde_texto

TP5_EJ2 = "0, 126, 279, 0, 0\n1, 230, 260, 1, 0\n2, 120, 272, 1, 1\n3, 160, 280, 1, 1"


def foto(*filas):
    return [PaginaFoto(str(p), c, u, r, m) for p, c, u, r, m in filas]


TP = foto((0, 126, 279, 0, 0), (1, 230, 260, 1, 0), (2, 120, 272, 1, 1), (3, 160, 280, 1, 1))


# ---------- Lógica ----------

def test_clase_nru_es_2r_mas_m():
    assert [p.clase for p in TP] == [0, 2, 3, 3]


def test_tp5_ej2():
    v = elegir_victimas(TP)
    assert v["NRU"]["victima"] == "0"
    assert v["FIFO"]["victima"] == "2"
    assert v["LRU"]["victima"] == "1"
    assert v["SEGUNDA"]["victima"] == "0"


def test_nru_desempata_por_la_mas_vieja():
    # 1 y 3 son de clase 1 (0-1); la 3 se cargó antes
    paginas = foto((0, 10, 50, 1, 0), (1, 30, 40, 0, 1), (2, 5, 60, 1, 1), (3, 20, 70, 0, 1))
    v = elegir_victimas(paginas)["NRU"]
    assert v["victima"] == "3"
    assert v["clase"] == 1
    assert v["empatadas"] == ["1", "3"]


def test_nru_sin_desempate():
    assert elegir_victimas(TP)["NRU"]["empatadas"] == ["0"]


def test_segunda_oportunidad_recorre_en_orden_de_carga_y_borra_r():
    v = elegir_victimas(TP)["SEGUNDA"]
    assert v["recorrido"] == [("2", 1), ("0", 0)]


def test_segunda_oportunidad_con_todas_r_en_1_da_la_vuelta_y_es_fifo():
    paginas = foto((0, 10, 50, 1, 0), (1, 5, 60, 1, 1))
    v = elegir_victimas(paginas)["SEGUNDA"]
    assert v["recorrido"] == [("1", 1), ("0", 1), ("1", 0)]
    assert v["victima"] == "1"


def test_fifo_y_lru_desempatan_por_el_orden_de_la_tabla():
    paginas = foto((0, 10, 50, 0, 0), (1, 10, 50, 0, 0))
    v = elegir_victimas(paginas)
    assert v["FIFO"]["victima"] == "0" and v["LRU"]["victima"] == "0"


@pytest.mark.parametrize("filas, fragmento", [
    ([], "al menos una página"),
    ([(0, 10, 50, 2, 0)], "R"),
    ([(0, 10, 50, 0, 3)], "M"),
    ([(0, 10, 5, 0, 0)], "antes de cargarse"),
    ([(0, 10, 50, 0, 0), (0, 20, 60, 0, 0)], "repetida"),
])
def test_fotos_invalidas(filas, fragmento):
    with pytest.raises(ValueError, match=fragmento):
        elegir_victimas(foto(*filas))


# ---------- Texto ----------

def test_leer_foto():
    assert leer_foto(TP5_EJ2) == TP


def test_leer_foto_acepta_letras_y_renglones_vacios():
    assert leer_foto("A, 1, 4, 1, 0\n\nB, 2, 3, 0, 0\n")[1] == PaginaFoto("B", 2, 3, 0, 0)


@pytest.mark.parametrize("texto, fragmento", [
    ("0, 126, 279, 0", "renglón 1"),
    ("0, 126, 279, 0, 0\n1, x, 260, 1, 0", "renglón 2"),
])
def test_leer_foto_con_errores(texto, fragmento):
    with pytest.raises(ValueError, match=fragmento):
        leer_foto(texto)


def test_victima_desde_texto():
    r = victima_desde_texto({"texto": TP5_EJ2})
    assert r["paginas"][0] == {"pagina": "0", "cargada": 126, "ultima_ref": 279, "r": 0, "m": 0, "clase": 0}
    assert r["victimas"]["NRU"]["victima"] == "0"
    assert r["victimas"]["SEGUNDA"]["recorrido"] == [["2", 1], ["0", 0]]


def test_victima_desde_texto_con_error():
    assert "renglón 1" in victima_desde_texto({"texto": "0, 1"})["error"]


def test_servidor_elige_la_victima():
    cliente = crear_app().test_client()
    r = cliente.post("/memoria-virtual/api/victima", json={"texto": TP5_EJ2}).get_json()
    assert r["victimas"]["LRU"]["victima"] == "1"
