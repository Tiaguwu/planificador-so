import json

import pytest

from memsim.web import comparar, simular, texto_a_lista

DATOS = {"trabajos": "A,0,3,60\nB,1,2,50", "memoria": 100, "estrategia": "a",
         "seleccion": 1, "carga": 2, "liberacion": 1}


def test_simular_devuelve_todo_y_es_json():
    resultado = simular(DATOS)

    json.dumps(resultado)
    assert set(resultado) == {"memoria", "trabajos", "eventos", "historial", "metricas",
                              "tipo", "particiones", "fragmentacion_interna", "fragmentacion_total"}
    assert resultado["metricas"]["retorno_tanda"] == 13
    assert resultado["metricas"]["fragmentacion"] == 340


def test_simular_eventos_con_tabla_e_historial():
    resultado = simular(DATOS)

    seleccion_a = resultado["eventos"][1]
    assert seleccion_a["tipo"] == "SELECCION" and seleccion_a["particion"] == 1
    assert seleccion_a["tabla"] == [
        {"id": 1, "inicio": 0, "tamanio": 60, "trabajo": "A"},
        {"id": 2, "inicio": 60, "tamanio": 40, "trabajo": None},
    ]
    assert resultado["historial"][8]["tarea"] == "CARGA"
    assert resultado["historial"][8]["estados"] == ["TERMINADO", "CARGANDO"]


def test_lista_y_texto_equivalentes_dan_lo_mismo():
    como_lista = [
        {"nombre": "A", "arribo": 0, "duracion": 3, "memoria": 60},
        {"nombre": "B", "arribo": 1, "duracion": 2, "memoria": 50},
    ]

    assert simular({**DATOS, "trabajos": como_lista}) == simular(DATOS)


@pytest.mark.parametrize(
    "cambio, se_menciona",
    [
        ({"memoria": 40}, "el trabajo A pide 60"),
        ({"estrategia": "z"}, "estrategia"),
        ({"carga": -1}, "carga"),
        ({"trabajos": "A,0,3"}, "línea 1"),
        ({"trabajos": [{"nombre": "A", "arribo": 0, "duracion": 0, "memoria": 10}]}, "trabajo 1"),
        ({"trabajos": ""}, "no hay trabajos"),
    ],
)
def test_datos_invalidos(cambio, se_menciona):
    resultado = simular({**DATOS, **cambio})

    assert set(resultado) == {"error"}
    assert se_menciona in resultado["error"]


def test_comparar_las_cuatro_estrategias():
    resultado = comparar(DATOS)

    json.dumps(resultado)
    assert [c["estrategia"] for c in resultado["comparacion"]] == ["a", "b", "c", "d"]


def test_texto_a_lista():
    assert texto_a_lista({"trabajos": "A,0,3,60"}) == {
        "trabajos": [{"nombre": "A", "arribo": 0, "duracion": 3, "memoria": 60}]
    }
