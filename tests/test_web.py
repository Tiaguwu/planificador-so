import json
import pytest
from schedsim.web import simular, comparar

DATOS = {"procesos": "P1,0,2,2,3,1", "politica": "a", "tip": 1, "tfp": 1, "tcp": 1}

def test_ok():
    r = simular(DATOS)
    json.dumps(r)
    assert r["procesos"] == [{"pid": 1, "nombre": "P1", "arribo": 0, "prioridad": 1, "rafagas": [2, 3, 2]}]

def test_ev():
    # P1: CPU 2, IO 3, CPU 2 -> distinto de escenario 4 (CPU1 al final)
    r = simular({**DATOS, "procesos": "P1,0,2,2,3,1"})
    print([ (e["tick"], e["tipo"]) for e in r["eventos"]])
    print([(h["cpu"], h["tarea"], h["estados"]) for h in r["historial"]])
    print(r["metricas"])

@pytest.mark.parametrize("cambio, campo", [({"tip": -1}, "tip"), ({"politica": "c", "quantum": 0}, "quantum"), ({"politica": "z"}, "politica"), ({"procesos": "P1,0,1"}, "línea 1"), ({"procesos": ""}, "no hay")])
def test_err(cambio, campo):
    r = simular({**DATOS, **cambio})
    assert set(r) == {"error"} and campo in r["error"]

def test_comp():
    r = comparar({**DATOS, "quantum": 2})
    json.dumps(r)
    assert [c["politica"] for c in r["comparacion"]] == list("abcde")
    print(r)
