import pytest

from simuladores.servidor import crear_app

DATOS = {"procesos": "P1,0,2,2,3,1", "politica": "a", "tip": 1, "tfp": 1, "tcp": 1}


@pytest.fixture
def cliente():
    return crear_app().test_client()


def test_la_pagina_de_planificacion(cliente):
    respuesta = cliente.get("/planificacion/")

    assert respuesta.status_code == 200
    assert "Planificación de procesos".encode() in respuesta.data


def test_simular_devuelve_el_resultado(cliente):
    respuesta = cliente.post("/planificacion/api/simular", json=DATOS)

    assert respuesta.status_code == 200
    assert respuesta.get_json()["metricas"]["retorno_tanda"] == 11


def test_simular_con_datos_invalidos_devuelve_400(cliente):
    respuesta = cliente.post("/planificacion/api/simular", json={**DATOS, "tip": -1})

    assert respuesta.status_code == 400
    assert "tip" in respuesta.get_json()["error"]


def test_simular_sin_json_devuelve_400(cliente):
    respuesta = cliente.post("/planificacion/api/simular", data="esto no es JSON")

    assert respuesta.status_code == 400


def test_comparar_devuelve_los_cinco(cliente):
    respuesta = cliente.post("/planificacion/api/comparar", json={**DATOS, "quantum": 2})

    assert respuesta.status_code == 200
    assert len(respuesta.get_json()["comparacion"]) == 5
