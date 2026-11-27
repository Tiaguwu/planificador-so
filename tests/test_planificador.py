import pytest
from schedsim.planificador import Planificador, FCFS, RoundRobin

def test_la_clase_base_no_se_puede_instanciar():
    with pytest.raises(TypeError):
        Planificador()


def test_fcfs_con_cola_vacia_no_elige_a_nadie():
    planificador = FCFS()

    assert planificador.elegir_proximo() is None


def test_fcfs_devuelve_los_procesos_en_el_orden_que_entraron(crear_proceso):
    planificador = FCFS()
    p1 = crear_proceso(pid=1)
    p2 = crear_proceso(pid=2)

    planificador.agregar_listo(p1)
    planificador.agregar_listo(p2)

    assert planificador.elegir_proximo() is p1


def test_fcfs_saca_al_proceso_de_la_cola(crear_proceso):
    planificador = FCFS()
    p1 = crear_proceso(pid=1)
    p2 = crear_proceso(pid=2)

    planificador.agregar_listo(p1)
    planificador.agregar_listo(p2)

    planificador.elegir_proximo()

    assert planificador.elegir_proximo() is p2


def test_fcfs_nunca_desaloja(crear_proceso):
    planificador = FCFS()
    corriendo = crear_proceso()

    assert not planificador.debe_desalojar(corriendo, 100)


@pytest.mark.parametrize("quantum", [0, -1, 2.5])
def test_rr_quantum_invalido_se_rechazan(quantum):
    with pytest.raises(ValueError, match="quantum"):
        RoundRobin(quantum)


def test_rr_no_desaloja_antes_de_cumplir_el_quantum(crear_proceso):
    planificador = RoundRobin(3)
    corriendo = crear_proceso()

    assert not planificador.debe_desalojar(corriendo, 2)


def test_rr_desaloja_al_cumplir_el_quantum(crear_proceso):
    planificador = RoundRobin(3)
    corriendo = crear_proceso()

    assert planificador.debe_desalojar(corriendo, 3)


def test_rr_devuelve_los_procesos_en_el_orden_que_entraron(crear_proceso):
    planificador = RoundRobin(3)
    p1 = crear_proceso(pid=1)
    p2 = crear_proceso(pid=2)

    planificador.agregar_listo(p1)
    planificador.agregar_listo(p2)

    assert planificador.elegir_proximo() is p1