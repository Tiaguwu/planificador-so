import json

import pytest

from discosim.web import comparar, simular
from simuladores.servidor import crear_app

PARCIAL = {
    "pistas": "100, 1000, 1050, 200, 2000, 550, 500, 220, 220, 700, 1000",
    "algoritmo": "SSTF", "stm": 20, "vr": 10000, "tt1s": 6 / 64, "tb": 2,
    "tp": 2000, "pc": 320, "sc": "C", "n": 5, "k": 6,
}


def test_simular_el_sstf_del_parcial():
    resultado = simular(PARCIAL)

    json.dumps(resultado)
    assert resultado["algoritmo"] == "SSTF"
    assert [p["hasta"] for p in resultado["pasos"]] == [220, 220, 200, 100, 500, 550, 700, 1000, 1000, 1050, 2000]
    assert resultado["distancia_total"] == 2120
    assert resultado["tiempos"]["cantidad_stm"] == 9
    assert resultado["tiempos"]["tat"] == pytest.approx(215.0625)


def test_simular_muestra_las_sublistas():
    resultado = simular({**PARCIAL, "algoritmo": "NSTEP"})

    assert resultado["sublistas"] == [[1, 2, 3, 4, 5], [6, 7, 8, 9, 10], [11]]


def test_las_pistas_pueden_venir_como_lista():
    assert simular({**PARCIAL, "pistas": [100, 1000, 1050, 200, 2000, 550, 500, 220, 220, 700, 1000]}) == simular(PARCIAL)


@pytest.mark.parametrize("pc, sentido", [(0, "CRECIENTE"), (2000, "DECRECIENTE")])
def test_en_un_extremo_el_sentido_lo_fija_la_posicion(pc, sentido):
    datos = {**PARCIAL, "algoritmo": "SCAN", "pc": pc}
    del datos["sc"]

    assert simular(datos)["sentido"] == sentido


def test_fifo_no_necesita_sentido():
    datos = {**PARCIAL, "algoritmo": "FIFO"}
    del datos["sc"]

    assert simular(datos)["sentido"] is None


@pytest.mark.parametrize(
    "cambio, se_menciona",
    [
        ({"sc": "X"}, "sc"),
        ({"algoritmo": "XYZ"}, "algoritmo"),
        ({"pistas": "100, 3000"}, "petición 2 pide la pista 3000"),
        ({"pistas": "100, abc"}, "número entero"),
        ({"pistas": ""}, "no tiene peticiones"),
        ({"pc": 2500}, "pc"),
        ({"vr": 0}, "vr"),
        ({"tb": 1.5}, "tb"),
        ({"algoritmo": "NSTEP", "n": 0}, "n debe"),
        ({"algoritmo": "FSCAN", "k": 20}, "k debe"),
        ({"modelo": "otro"}, "modelo"),
    ],
)
def test_datos_invalidos(cambio, se_menciona):
    resultado = simular({**PARCIAL, **cambio})

    assert set(resultado) == {"error"}
    assert se_menciona in resultado["error"]


def test_comparar_los_once_algoritmos():
    resultado = comparar(PARCIAL)

    json.dumps(resultado)
    nombres = [c["nombre"] for c in resultado["comparacion"]]
    assert nombres == ["FIFO", "LIFO", "SSTF", "SCAN", "C-SCAN", "LOOK", "C-LOOK", "N-STEP-SCAN", "F-SCAN",
                       "N-STEP-LOOK", "F-LOOK"]
    sstf = resultado["comparacion"][2]
    assert sstf["distancia_total"] == 2120


def test_comparar_con_seek_proporcional():
    resultado = comparar({**PARCIAL, "modelo": "proporcional"})

    tat = {c["algoritmo"]: c["tat"] for c in resultado["comparacion"]}
    assert tat["SSTF"] == pytest.approx(98.6625)
    assert tat["SSTF"] < tat["LOOK"]


def test_servidor_de_disco():
    cliente = crear_app().test_client()

    assert cliente.get("/disco/").status_code == 200
    assert b'href="disco/"' in cliente.get("/").data
    assert cliente.post("/disco/api/simular", json=PARCIAL).status_code == 200
    assert cliente.post("/disco/api/simular", json={**PARCIAL, "vr": 0}).status_code == 400
    assert cliente.post("/disco/api/comparar", json=PARCIAL).status_code == 200
