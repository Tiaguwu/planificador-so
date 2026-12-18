"""Tasa de aciertos de la TLB necesaria para un objetivo (VM-41): TP 5, ejercicio 13.

Leer una palabra de la tabla de páginas cuesta 5 ns de sobrecarga; buscar en la TLB, 1 ns.
¿Qué proporción de aciertos baja la sobrecarga promedio a 2 ns?
sobrecarga = t_TLB + (1 − h) × t_tabla  ->  h = 1 − (objetivo − t_TLB) / t_tabla = 0,8
Con el acceso al dato incluido (TAE): TAE = t_TLB + t_mem + (1 − h) × t_mem.
"""

import pytest

from vmsim.calculos import tasa_aciertos_necesaria
from simuladores.servidor import crear_app


def test_tp5_ej13_sobrecarga():
    assert tasa_aciertos_necesaria(t_tlb=1, t_mem=5, objetivo=2, incluye_dato=False) == pytest.approx(0.8)


def test_con_el_dato_incluido_es_el_mismo_h_si_se_suma_t_mem():
    assert tasa_aciertos_necesaria(t_tlb=1, t_mem=5, objetivo=7) == pytest.approx(0.8)


def test_tae_de_la_formula_de_la_tlb():
    # t_TLB 20, t_mem 100: TAE con h = 0,8 es 0,8 × 120 + 0,2 × 220 = 140 (ejemplo de localidad)
    assert tasa_aciertos_necesaria(t_tlb=20, t_mem=100, objetivo=140) == pytest.approx(0.8)


def test_si_el_objetivo_ya_se_cumple_sin_aciertos_alcanza_con_0():
    assert tasa_aciertos_necesaria(t_tlb=1, t_mem=5, objetivo=9, incluye_dato=False) == 0


@pytest.mark.parametrize("objetivo", [0.5, 1])
def test_un_objetivo_imposible_se_rechaza(objetivo):
    # ni acertando siempre se baja de t_TLB (más t_mem si se cuenta el dato)
    with pytest.raises(ValueError, match="imposible"):
        tasa_aciertos_necesaria(t_tlb=1, t_mem=5, objetivo=objetivo, incluye_dato=False)


def test_justo_en_el_minimo_hace_falta_acertar_siempre():
    assert tasa_aciertos_necesaria(t_tlb=1, t_mem=5, objetivo=1.000001, incluye_dato=False) == pytest.approx(1, abs=1e-5)


@pytest.mark.parametrize("campo, valor", [("t_tlb", -1), ("t_mem", 0)])
def test_tiempos_invalidos(campo, valor):
    datos = {"t_tlb": 1, "t_mem": 5, "objetivo": 2, campo: valor}
    with pytest.raises(ValueError):
        tasa_aciertos_necesaria(**datos)


def test_servidor_calcula_la_tasa():
    cliente = crear_app().test_client()
    r = cliente.post("/memoria-virtual/api/tasa-tlb", json={"t_tlb": "1", "t_mem": "5", "objetivo": "2", "incluye_dato": False})
    assert r.status_code == 200 and r.get_json()["h"] == pytest.approx(0.8)
    r = cliente.post("/memoria-virtual/api/tasa-tlb", json={"t_tlb": 1, "t_mem": 5, "objetivo": "0,5", "incluye_dato": False})
    assert r.status_code == 400 and "imposible" in r.get_json()["error"]
