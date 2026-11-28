import json

import pytest

from schedsim.web import comparar, simular

DATOS = {"procesos": "P1,0,2,2,3,1", "politica": "a", "tip": 1, "tfp": 1, "tcp": 1}


def test_simular_devuelve_todo_y_es_json():
    resultado = simular(DATOS)

    json.dumps(resultado)
    assert set(resultado) == {"procesos", "eventos", "historial", "metricas"}
    assert resultado["procesos"] == [{"pid": 1, "nombre": "P1"}]


def test_simular_eventos_e_historial_como_texto():
    resultado = simular(DATOS)

    assert [(e["tick"], e["tipo"]) for e in resultado["eventos"]] == [
        (0, "ARRIBO"),
        (1, "ADMITIR"),
        (2, "DESPACHAR"),
        (4, "ESPERAR_EVENTO"),
        (7, "OCURRE_EVENTO"),
        (7, "ATENCION_INTERRUPCION_ES"),
        (8, "DESPACHAR"),
        (10, "LIBERAR"),
        (11, "FIN_PROCESO"),
    ]
    assert resultado["eventos"][2]["texto"] == (
        "t=  2 | P1 | es despachado (fin del TCP): Listo → Ejecutando"
    )
    assert [(h["cpu"], h["tarea"]) for h in resultado["historial"]] == [
        ("SO", "TIP"),
        ("SO", "TCP"),
        ("PROCESO", None),
        ("PROCESO", None),
        ("DESOCUPADA", None),
        ("DESOCUPADA", None),
        ("DESOCUPADA", None),
        ("SO", "TCP"),
        ("PROCESO", None),
        ("PROCESO", None),
        ("SO", "TFP"),
    ]
    assert resultado["historial"][4]["estados"] == ["BLOQUEADO"]


def test_simular_metricas():
    metricas = simular(DATOS)["metricas"]

    assert metricas["retorno_tanda"] == 11
    assert metricas["cpu_so"] == 4
    assert metricas["cpu_procesos"] == 4
    assert metricas["cpu_desocupada"] == 3
    [p1] = metricas["procesos"]
    assert p1["retorno"] == 11
    assert p1["retorno_normalizado"] == pytest.approx(2.75)
    assert p1["tiempo_listo"] == 2


@pytest.mark.parametrize(
    "cambio, se_menciona",
    [
        ({"tip": -1}, "tip"),
        ({"politica": "c", "quantum": 0}, "quantum"),
        ({"politica": "z"}, "politica"),
        ({"procesos": "P1,0,1"}, "línea 1"),
        ({"procesos": ""}, "no hay procesos"),
    ],
)
def test_simular_datos_invalidos(cambio, se_menciona):
    resultado = simular({**DATOS, **cambio})

    assert set(resultado) == {"error"}
    assert se_menciona in resultado["error"]


def test_comparar_los_cinco_algoritmos():
    resultado = comparar({**DATOS, "quantum": 2})

    json.dumps(resultado)
    assert [c["politica"] for c in resultado["comparacion"]] == ["a", "b", "c", "d", "e"]