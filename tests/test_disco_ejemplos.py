import pytest

from discosim.ejemplos import EJEMPLOS
from discosim.web import ALGORITMOS, comparar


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