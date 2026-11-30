import json

import pytest

from discosim.ejemplos import EJEMPLOS
from discosim.web import ALGORITMOS, comparar, ejemplos
from simuladores.servidor import crear_app


def ganadores(datos):
    filas = comparar(datos)["comparacion"]
    minimo = min(fila["tat"] for fila in filas)
    return {fila["algoritmo"] for fila in filas if fila["tat"] == pytest.approx(minimo)}


@pytest.mark.parametrize("ejemplo", EJEMPLOS, ids=[e["nombre"] for e in EJEMPLOS])
def test_en_cada_ejemplo_ganan_los_esperados(ejemplo):
    assert ganadores(ejemplo["datos"]) == ejemplo["ganadores"]


def test_cada_algoritmo_gana_en_algun_ejemplo():
    todos = set().union(*(e["ganadores"] for e in EJEMPLOS))
    assert todos == set(ALGORITMOS)


@pytest.mark.parametrize("ejemplo", EJEMPLOS, ids=[e["nombre"] for e in EJEMPLOS])
def test_cada_ejemplo_cumple_la_consigna(ejemplo):
    assert len(ejemplo["datos"]["pistas"]) >= 15
    assert ejemplo["datos"]["modelo"] == "proporcional"
    assert ejemplo["conclusion"]
    assert ejemplo["datos"]["algoritmo"] in ejemplo["ganadores"]


def test_los_ejemplos_en_json_para_la_pagina():
    resultado = ejemplos()

    json.dumps(resultado)
    assert len(resultado) == len(EJEMPLOS)
    fifo = resultado[0]
    assert fifo["nombre"] == "FIFO gana"
    assert fifo["datos"]["pistas"].startswith("950, 900, 850")
    assert fifo["ganadores"] == ["FIFO"]
    assert fifo["conclusion"] == EJEMPLOS[0]["conclusion"]


def test_servidor_entrega_los_ejemplos():
    respuesta = crear_app().test_client().get("/disco/api/ejemplos")

    assert respuesta.status_code == 200
    assert len(respuesta.get_json()) == len(EJEMPLOS)
