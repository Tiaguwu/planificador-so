import pytest

from memsim.estrategias import FirstFit
from memsim.metricas import calcular_metricas
from memsim.motor import Motor
from memsim.trabajo import Trabajo


def simular(trabajos, seleccion, carga, liberacion):
    motor = Motor(trabajos, FirstFit(), 100, seleccion=seleccion, carga=carga, liberacion=liberacion)
    eventos = motor.ejecutar()
    return calcular_metricas(eventos, trabajos, motor.fragmentacion)


def test_escenario_1():
    m = simular([Trabajo("A", 0, 3, 60), Trabajo("B", 1, 2, 50)], 0, 0, 0)

    assert [(t.nombre, t.retorno) for t in m.trabajos] == [("A", 3), ("B", 4)]
    assert m.retorno_tanda == 5
    assert m.retorno_medio == pytest.approx(3.5)
    assert m.fragmentacion == 120


def test_escenario_2():
    m = simular([Trabajo("A", 0, 3, 60), Trabajo("B", 1, 2, 50)], 1, 2, 1)

    assert [(t.nombre, t.retorno) for t in m.trabajos] == [("A", 7), ("B", 12)]
    assert m.retorno_tanda == 13
    assert m.retorno_medio == pytest.approx(9.5)
    assert m.fragmentacion == 340


def test_retorno_de_la_tanda_desde_el_primer_arribo():
    m = simular([Trabajo("A", 4, 3, 60)], 0, 0, 0)

    assert m.retorno_tanda == 3