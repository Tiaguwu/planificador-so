import pytest

from schedsim.web import simular, texto_a_lista

BASE = {"politica": "a", "tip": 1, "tfp": 1, "tcp": 1}


def test_lista_con_rafagas_distintas():
    procesos = [{"nombre": "P1", "arribo": 0, "prioridad": 1, "rafagas": [2, 3, 1]}]

    resultado = simular({**BASE, "procesos": procesos})

    assert resultado["metricas"]["retorno_tanda"] == 10
    assert [(e["tick"], e["tipo"]) for e in resultado["eventos"]][-2:] == [
        (9, "LIBERAR"),
        (10, "FIN_PROCESO"),
    ]


def test_lista_y_texto_equivalentes_dan_lo_mismo():
    como_lista = [{"nombre": "A", "arribo": 0, "prioridad": 1, "rafagas": [3, 2, 3]}]

    assert simular({**BASE, "procesos": como_lista}) == simular({**BASE, "procesos": "A,0,2,3,2,1"})


@pytest.mark.parametrize(
    "proceso, se_menciona",
    [
        ({"nombre": "A", "arribo": 0, "prioridad": 1, "rafagas": [3, 2]}, "terminar con"),
        ({"nombre": "A", "arribo": 0, "prioridad": 1, "rafagas": []}, "vacía"),
        ({"nombre": "A", "arribo": 0, "prioridad": 1, "rafagas": [3, 0, 1]}, "entero mayor que 0"),
        ({"nombre": "A", "arribo": -1, "prioridad": 1, "rafagas": [3]}, "tiempo_llegada"),
        ({"nombre": "A", "arribo": 0, "prioridad": 101, "rafagas": [3]}, "prioridad"),
        ({"nombre": "A", "arribo": 0, "prioridad": 1}, "lista de ráfagas"),
    ],
)
def test_lista_invalida_dice_que_proceso(proceso, se_menciona):
    valido = {"nombre": "OK", "arribo": 0, "prioridad": 1, "rafagas": [1]}

    resultado = simular({**BASE, "procesos": [valido, proceso]})

    assert set(resultado) == {"error"}
    assert "proceso 2" in resultado["error"]
    assert se_menciona in resultado["error"]


def test_lista_con_nombre_repetido():
    p = {"nombre": "A", "arribo": 0, "prioridad": 1, "rafagas": [1]}

    assert "repetido" in simular({**BASE, "procesos": [p, p]})["error"]


def test_texto_a_lista():
    assert texto_a_lista({"procesos": "A,0,2,3,2,1\nB,1,1,4,0,50"}) == {
        "procesos": [
            {"nombre": "A", "arribo": 0, "prioridad": 1, "rafagas": [3, 2, 3]},
            {"nombre": "B", "arribo": 1, "prioridad": 50, "rafagas": [4]},
        ]
    }
    assert "línea 1" in texto_a_lista({"procesos": "A,0"})["error"]