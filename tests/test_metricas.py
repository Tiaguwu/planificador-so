import pytest

from schedsim.metricas import calcular_metricas
from schedsim.motor import Motor
from schedsim.planificador import FCFS, SPN, SRTN, Prioridad, RoundRobin
from schedsim.process import TipoRafaga


def simular(procesos, planificador, tip, tfp, tcp):
    eventos = Motor(procesos, planificador, tip=tip, tfp=tfp, tcp=tcp).ejecutar()
    return calcular_metricas(eventos, procesos, tip=tip, tfp=tfp, tcp=tcp)


def test_un_proceso(crear_proceso):
    p1 = crear_proceso(pid=1, rafagas=[(TipoRafaga.CPU, 3)])

    m = simular ([p1], FCFS(), tip=1, tfp=1, tcp=1)

    [mp] = m.procesos
    assert mp.nombre == "P1"
    assert mp.retorno == 6
    assert mp.retorno_normalizado == 2
    assert mp.tiempo_listo == 1


def test_un_proceso_con_es(crear_proceso):
    p1 = crear_proceso(pid=1, rafagas=[(TipoRafaga.CPU, 2), (TipoRafaga.IO, 3), (TipoRafaga.CPU, 1)])

    m = simular([p1], FCFS(), tip=1, tfp=1, tcp=1)

    [mp] = m.procesos
    assert mp.retorno == 10
    assert mp.retorno_normalizado == pytest.approx(10 / 3)
    assert mp.tiempo_listo == 2
    assert m.cpu_so == 4
    assert m.cpu_procesos == 3
    assert m.cpu_desocupada == 3


def test_dos_procesos_retorno_de_la_tanda_y_medio(crear_proceso):
    p1 = crear_proceso(pid=1, rafagas=[(TipoRafaga.CPU, 2)])
    p2 = crear_proceso(pid=2, rafagas=[(TipoRafaga.CPU, 3)])

    m = simular([p1,p2], FCFS(), tip=1, tfp=1, tcp=1)

    assert m.retorno_tanda == 11
    assert m.retorno_medio == pytest.approx(8.5)


def test_retorno_de_la_tanda_desde_el_primer_arribo(crear_proceso):
    p1 = crear_proceso(pid=1, rafagas=[(TipoRafaga.CPU, 3)], tiempo_llegada=2)

    m = simular([p1], FCFS(), tip=1, tfp=1, tcp=1)

    assert m.retorno_tanda == 6
    assert m.cpu_desocupada == 0


def test_cpu_desocupada_entre_dos_procesos(crear_proceso):
    p1 = crear_proceso(pid=1, rafagas=[(TipoRafaga.CPU, 2)])
    p2 = crear_proceso(pid=2, rafagas=[(TipoRafaga.CPU, 1)], tiempo_llegada=7)

    m = simular([p1,p2], FCFS(), tip=1, tfp=1, tcp=1)

    assert m.cpu_desocupada == 2


@pytest.mark.parametrize(
    "crear_planificador",
    [FCFS, lambda: RoundRobin(2), SPN, SRTN, Prioridad],
    ids=["FCFS", "RR", "SPN", "SRTN", "Prioridad"],
)
def test_la_cpu_desocupada_nunca_es_negativa(crear_proceso, crear_planificador):
    procesos = [
        crear_proceso(pid=1, rafagas=[(TipoRafaga.CPU, 3), (TipoRafaga.IO, 2), (TipoRafaga.CPU, 1)], prioridad=1),
        crear_proceso(pid=2, rafagas=[(TipoRafaga.CPU, 2)], tiempo_llegada=5, prioridad=1),
        crear_proceso(pid=3, rafagas=[(TipoRafaga.CPU, 2), (TipoRafaga.IO, 1), (TipoRafaga.CPU, 2)], tiempo_llegada=12, prioridad=10),
    ]

    m = simular(procesos, crear_planificador(), tip=1, tfp=2, tcp=1)

    assert m.cpu_desocupada >= 0