import json

import pytest

from simuladores.servidor import crear_app
from vmsim.ejemplos import EJEMPLOS
from vmsim.web import ALGORITMOS, comparar, ejemplos

REALES = [clave for clave in ALGORITMOS if clave != "OPTIMO"]
CON_GANADORES = [e for e in EJEMPLOS if "ganadores" in e]


def ganadores(datos):
    filas = [f for f in comparar(datos)["comparacion"] if f["algoritmo"] != "OPTIMO"]
    minimo = min(f["fallos"] for f in filas)
    return {f["algoritmo"] for f in filas if f["fallos"] == minimo}


@pytest.mark.parametrize("ejemplo", CON_GANADORES, ids=[e["nombre"] for e in CON_GANADORES])
def test_en_cada_ejemplo_gana_el_esperado(ejemplo):
    assert ganadores(ejemplo["datos"]) == ejemplo["ganadores"]
    assert ejemplo["datos"]["algoritmo"] in ejemplo["ganadores"]


def test_cada_algoritmo_real_gana_en_algun_ejemplo():
    assert set().union(*(e["ganadores"] for e in CON_GANADORES)) == set(REALES)


def test_el_ejemplo_de_belady_tiene_mas_fallos_con_mas_marcos():
    ejemplo = next(e for e in EJEMPLOS if "belady" in e)
    algoritmo, marcos = ejemplo["belady"]["algoritmo"], ejemplo["belady"]["marcos"]

    curva = next(f["curva"] for f in comparar(ejemplo["datos"])["comparacion"] if f["algoritmo"] == algoritmo)
    assert curva[marcos - 1] > curva[marcos - 2]


@pytest.mark.parametrize("ejemplo", EJEMPLOS, ids=[e["nombre"] for e in EJEMPLOS])
def test_cada_ejemplo_tiene_conclusion_y_datos_validos(ejemplo):
    assert ejemplo["conclusion"]
    assert "error" not in comparar(ejemplo["datos"])


def test_los_ejemplos_en_json_para_la_pagina():
    resultado = ejemplos()

    json.dumps(resultado)
    assert len(resultado) == len(EJEMPLOS)
    assert resultado[0]["nombre"] == "FIFO gana"
    assert resultado[0]["ganadores"] == ["FIFO"]
    assert resultado[3]["ganadores"] == ["Reloj mejorado"]
    assert resultado[4]["ganadores"] == []


def test_servidor_entrega_los_ejemplos():
    respuesta = crear_app().test_client().get("/memoria-virtual/api/ejemplos")

    assert respuesta.status_code == 200
    assert len(respuesta.get_json()) == len(EJEMPLOS)


def test_la_cadena_de_la_clase_da_15_fallos_con_fifo():
    ejemplo = next(e for e in EJEMPLOS if "clase" in e)

    fifo = next(f for f in comparar(ejemplo["datos"])["comparacion"] if f["algoritmo"] == "FIFO")
    assert fifo["fallos"] == ejemplo["clase"]["fallos"] == 15
