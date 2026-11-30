import json

import pytest

from memsim.ejemplos import EJEMPLOS
from memsim.programa import ESTRATEGIAS
from memsim.web import comparar, ejemplos
from simuladores.servidor import crear_app

IDS = [e["nombre"] for e in EJEMPLOS]


def ganadora(datos):
    filas = comparar(datos)["comparacion"]
    orden = sorted(filas, key=lambda f: (round(f["retorno_medio"], 6), f["fragmentacion"]))
    primera, segunda = orden[0], orden[1]
    assert (round(primera["retorno_medio"], 6), primera["fragmentacion"]) != \
           (round(segunda["retorno_medio"], 6), segunda["fragmentacion"]), "hay empate"
    return primera["estrategia"]


@pytest.mark.parametrize("ejemplo", EJEMPLOS, ids=IDS)
def test_en_cada_tanda_gana_la_esperada(ejemplo):
    assert ganadora(ejemplo["datos"]) == ejemplo["ganadora"]


def test_cada_estrategia_gana_una_tanda():
    assert sorted(e["ganadora"] for e in EJEMPLOS) == sorted(ESTRATEGIAS)


def test_las_tandas_son_de_caracteristicas_distintas():
    caracteristicas = [e["caracteristica"] for e in EJEMPLOS]
    assert len(EJEMPLOS) >= 4
    assert len(set(caracteristicas)) == len(caracteristicas)


@pytest.mark.parametrize("ejemplo", EJEMPLOS, ids=IDS)
def test_cada_tanda_simula_su_ganadora_y_tiene_conclusion(ejemplo):
    assert ejemplo["datos"]["estrategia"] == ejemplo["ganadora"]
    assert ejemplo["datos"]["seleccion"] == ejemplo["datos"]["carga"] == ejemplo["datos"]["liberacion"] == 0
    assert ejemplo["conclusion"]


def test_los_ejemplos_en_json_para_la_pagina():
    resultado = ejemplos()

    json.dumps(resultado)
    assert len(resultado) == len(EJEMPLOS)
    assert resultado[0]["nombre"] == "First-fit gana"
    assert resultado[0]["ganadora"] == "First-fit"
    assert resultado[0]["datos"]["trabajos"][0] == {"nombre": "T1", "arribo": 0, "duracion": 6, "memoria": 35}


def test_servidor_entrega_los_ejemplos():
    respuesta = crear_app().test_client().get("/memoria/api/ejemplos")

    assert respuesta.status_code == 200
    assert len(respuesta.get_json()) == len(EJEMPLOS)
