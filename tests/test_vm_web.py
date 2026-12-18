import json

import pytest

from simuladores.servidor import crear_app
from vmsim.web import comparar, simular

SILBERSCHATZ = "7,0,1,2,0,3,0,4,2,3,0,3,2,1,2,0,1,7,0,1"


def test_simular_fifo_de_silberschatz_y_es_json():
    resultado = simular({"referencias": SILBERSCHATZ, "marcos": 3, "algoritmo": "FIFO"})

    json.dumps(resultado)
    assert resultado["nombre"] == "FIFO"
    assert resultado["fallos"] == 15 and resultado["reemplazos"] == 12
    assert resultado["tasa"] == pytest.approx(0.75)
    assert len(resultado["pasos"]) == 20
    assert resultado["pasos"][3] == {
        "pagina": 2, "escritura": False, "marcos": [2, 0, 1], "fallo": True, "victima": 7,
        "a_disco": False, "bits_r": None, "bits_m": None, "puntero": None, "recorrido": [],
    }


def test_simular_reloj_trae_bits_puntero_y_recorrido():
    paso = simular({"referencias": "1, 2, 3, 4", "marcos": 3, "algoritmo": "reloj"})["pasos"][-1]

    assert paso["bits_r"] == [1, 0, 0]
    assert paso["puntero"] == 1
    assert paso["recorrido"] == [0, 1, 2, 0]


def test_las_referencias_pueden_venir_como_lista():
    texto = simular({"referencias": "1, 2w, 3", "marcos": 2, "algoritmo": "LRU"})
    lista = simular({"referencias": [1, "2w", 3], "marcos": 2, "algoritmo": "LRU"})

    assert texto == lista
    assert (texto["pasos"][1]["pagina"], texto["pasos"][1]["escritura"]) == (2, True)


@pytest.mark.parametrize("datos, campo", [
    ({"referencias": "", "marcos": 3, "algoritmo": "FIFO"}, "referencias"),
    ({"referencias": "1, 3x", "marcos": 3, "algoritmo": "FIFO"}, "referencia 2"),
    ({"referencias": "1", "marcos": "tres", "algoritmo": "FIFO"}, "marcos"),
    ({"referencias": "1", "marcos": 0, "algoritmo": "FIFO"}, "marcos"),
    ({"referencias": "1", "marcos": 21, "algoritmo": "FIFO"}, "marcos"),
    ({"referencias": "1", "marcos": 3, "algoritmo": "LFU"}, "algoritmo"),
])
def test_datos_invalidos_nombran_el_campo(datos, campo):
    assert campo in simular(datos)["error"]


def test_comparar_los_cinco_con_la_curva_de_belady():
    resultado = comparar({"referencias": "1,2,3,4,1,2,5,1,2,3,4,5", "marcos": 3})

    json.dumps(resultado)
    por_algoritmo = {c["algoritmo"]: c for c in resultado["comparacion"]}
    assert list(por_algoritmo) == ["OPTIMO", "FIFO", "LRU", "RELOJ", "RELOJ_MEJORADO"]
    assert por_algoritmo["FIFO"]["fallos"] == 9
    assert resultado["curva_marcos"] == [1, 2, 3, 4, 5]
    assert por_algoritmo["FIFO"]["curva"][2:4] == [9, 10]     # 3 marcos: 9; 4 marcos: 10 (Belady)
    assert all(c["fallos"] >= por_algoritmo["OPTIMO"]["fallos"] for c in resultado["comparacion"])


def test_servidor_pagina_y_api_de_memoria_virtual():
    cliente = crear_app().test_client()

    assert cliente.get("/memoria-virtual/").status_code == 200
    ok = cliente.post("/memoria-virtual/api/simular", json={"referencias": "1,2", "marcos": 1, "algoritmo": "FIFO"})
    assert ok.status_code == 200 and ok.get_json()["fallos"] == 2
    mal = cliente.post("/memoria-virtual/api/simular", json={"referencias": "1", "marcos": 0, "algoritmo": "FIFO"})
    assert mal.status_code == 400 and "marcos" in mal.get_json()["error"]
    assert cliente.post("/memoria-virtual/api/comparar", json={"referencias": "1,2", "marcos": 1}).status_code == 200
