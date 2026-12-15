import pytest

from simuladores.servidor import crear_app

MEMORIA = {"trabajos": "A,0,3,60\nB,1,2,50", "memoria": 100, "estrategia": "a",
           "seleccion": 1, "carga": 2, "liberacion": 1}


@pytest.fixture
def cliente():
    return crear_app().test_client()


def test_la_portada_enlaza_a_los_simuladores(cliente):
    respuesta = cliente.get("/")

    assert respuesta.status_code == 200
    assert b'href="planificacion/"' in respuesta.data
    assert b'href="memoria/"' in respuesta.data
    assert b'href="memoria-virtual/"' in respuesta.data
    assert b'href="disco/"' in respuesta.data


@pytest.mark.parametrize("ruta", ["/planificacion/", "/memoria/", "/memoria-virtual/", "/disco/"])
def test_cada_simulador_tiene_enlace_a_la_portada(cliente, ruta):
    respuesta = cliente.get(ruta)

    assert respuesta.status_code == 200
    assert b'href="../"' in respuesta.data


def test_sin_barra_final_redirige(cliente):
    respuesta = cliente.get("/memoria")

    assert respuesta.status_code == 308
    assert respuesta.headers["Location"].endswith("/memoria/")


def test_pagina_de_memoria(cliente):
    respuesta = cliente.get("/memoria/")

    assert respuesta.status_code == 200
    assert "Particiones dinámicas".encode() in respuesta.data


def test_memoria_simular(cliente):
    respuesta = cliente.post("/memoria/api/simular", json=MEMORIA)

    assert respuesta.status_code == 200
    assert respuesta.get_json()["metricas"]["fragmentacion"] == 240


def test_memoria_datos_invalidos(cliente):
    respuesta = cliente.post("/memoria/api/simular", json={**MEMORIA, "memoria": 40})

    assert respuesta.status_code == 400


def test_memoria_comparar_y_trabajos(cliente):
    assert len(cliente.post("/memoria/api/comparar", json=MEMORIA).get_json()["comparacion"]) == 4
    assert cliente.post("/memoria/api/trabajos", json={"trabajos": "A,0,3,60"}).status_code == 200


def test_el_servidor_entrega_anime_js_para_las_animaciones(cliente):
    respuesta = cliente.get("/static/vendor/anime.esm.min.js")

    assert respuesta.status_code == 200
    assert b"createTimeline" in respuesta.data


def test_anime_js_viene_con_su_licencia(cliente):
    respuesta = cliente.get("/static/vendor/anime-LICENSE.txt")

    assert respuesta.status_code == 200
    assert b"MIT" in respuesta.data
