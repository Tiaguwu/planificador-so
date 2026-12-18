"""Predicción de la próxima ráfaga por envejecimiento (W18): TP 3, ejercicio 8.

Con a = 1/2 y las ejecuciones 40, 20, 40, 15 (de la más vieja a la más reciente):
estimación = a × medida + (1 − a) × estimación anterior, empezando por la primera medida:
40 -> 30 -> 35 -> 25, que es 40/8 + 20/8 + 40/4 + 15/2 (Tanenbaum).
"""

import pytest

from schedsim.envejecimiento import predecir
from schedsim.web import predecir_rafaga
from simuladores.servidor import crear_app


def test_tp3_ej8():
    p = predecir([40, 20, 40, 15], a=0.5)
    assert p.estimaciones == pytest.approx([40, 30, 35, 25])
    assert p.prediccion == pytest.approx(25)


def test_el_peso_de_cada_medida():
    # 40/8 + 20/8 + 40/4 + 15/2: la más reciente pesa la mitad
    assert predecir([40, 20, 40, 15], a=0.5).pesos == pytest.approx([1 / 8, 1 / 8, 1 / 4, 1 / 2])


@pytest.mark.parametrize("a, prediccion", [(1, 15), (0, 40)])
def test_los_extremos_de_a(a, prediccion):
    # a = 1: solo cuenta la última; a = 0: nunca cambia la primera
    assert predecir([40, 20, 40, 15], a=a).prediccion == pytest.approx(prediccion)


def test_con_una_estimacion_inicial():
    p = predecir([40, 20, 40, 15], a=0.5, inicial=10)
    assert p.estimaciones == pytest.approx([25, 22.5, 31.25, 23.125])
    assert sum(p.pesos) + p.peso_inicial == pytest.approx(1)     # 1/16 para la inicial


@pytest.mark.parametrize("medidas, a", [([], 0.5), ([40, -1], 0.5), ([40], 1.5), ([40], -0.1)])
def test_datos_invalidos(medidas, a):
    with pytest.raises(ValueError):
        predecir(medidas, a=a)


# ---------- Web ----------

def test_web_acepta_fracciones_y_coma():
    for a in ("1/2", "0,5", 0.5):
        r = predecir_rafaga({"medidas": "40, 20, 40, 15", "a": a})
        assert r["prediccion"] == pytest.approx(25)
        assert r["estimaciones"] == pytest.approx([40, 30, 35, 25])


def test_web_con_inicial():
    r = predecir_rafaga({"medidas": "40 20 40 15", "a": "1/2", "inicial": "10"})
    assert r["prediccion"] == pytest.approx(23.125)


@pytest.mark.parametrize("datos, fragmento", [
    ({"medidas": "", "a": "1/2"}, "medidas"),
    ({"medidas": "40, x", "a": "1/2"}, "medida 2"),
    ({"medidas": "40", "a": "3/2"}, "a"),
    ({"medidas": "40", "a": "1/0"}, "a"),
])
def test_web_errores(datos, fragmento):
    r = predecir_rafaga(datos)
    assert list(r) == ["error"] and fragmento in r["error"]


def test_servidor_predice():
    cliente = crear_app().test_client()
    r = cliente.post("/planificacion/api/envejecimiento", json={"medidas": "40, 20, 40, 15", "a": "1/2"})
    assert r.status_code == 200 and r.get_json()["prediccion"] == pytest.approx(25)
    assert cliente.post("/planificacion/api/envejecimiento", json={"medidas": ""}).status_code == 400
