import pytest
from schedsim.planificador import Planificador, FCFS, RoundRobin, SPN, SRTN, PorCriterio, Prioridad
from schedsim.process import TipoRafaga
from schedsim.eventos import Causa

def test_la_clase_base_no_se_puede_instanciar():
    with pytest.raises(TypeError):
        Planificador()


def test_por_criterio_no_se_puede_instanciar():
    with pytest.raises(TypeError):
        PorCriterio()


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

    assert planificador.debe_desalojar(corriendo, 100) is None


@pytest.mark.parametrize("quantum", [0, -1, 2.5])
def test_rr_quantum_invalido_se_rechazan(quantum):
    with pytest.raises(ValueError, match="quantum"):
        RoundRobin(quantum)


def test_rr_no_desaloja_antes_de_cumplir_el_quantum(crear_proceso):
    planificador = RoundRobin(3)
    corriendo = crear_proceso()

    assert planificador.debe_desalojar(corriendo, 2) is None


def test_rr_desaloja_al_cumplir_el_quantum(crear_proceso):
    planificador = RoundRobin(3)
    corriendo = crear_proceso()

    assert planificador.debe_desalojar(corriendo, 3) == Causa.QUANTUM


def test_rr_devuelve_los_procesos_en_el_orden_que_entraron(crear_proceso):
    planificador = RoundRobin(3)
    p1 = crear_proceso(pid=1)
    p2 = crear_proceso(pid=2)

    planificador.agregar_listo(p1)
    planificador.agregar_listo(p2)

    assert planificador.elegir_proximo() is p1


def test_spn_con_cola_vacia_no_elige_a_nadie():
    planificador = SPN()

    assert planificador.elegir_proximo() is None


def test_spn_elige_la_rafaga_mas_corta(crear_proceso):
    planificador = SPN()
    p1 = crear_proceso(pid=1, rafagas=[(TipoRafaga.CPU, 5)])
    p2 = crear_proceso(pid=2, rafagas=[(TipoRafaga.CPU, 2)])

    planificador.agregar_listo(p1)
    planificador.agregar_listo(p2)

    assert planificador.elegir_proximo() is p2


def test_spn_empate_en_rafaga_y_gana_la_mayor_prioridad(crear_proceso):
    planificador = SPN()
    p1 = crear_proceso(pid=1, rafagas=[(TipoRafaga.CPU, 2)], prioridad=1)
    p2 = crear_proceso(pid=2, rafagas=[(TipoRafaga.CPU, 2)], prioridad=10)

    planificador.agregar_listo(p1)
    planificador.agregar_listo(p2)

    assert planificador.elegir_proximo() is p2


def test_spn_empate_en_rafaga_y_prioridad_gana_el_primero_en_llegar(crear_proceso):
    planificador = SPN()
    p1 = crear_proceso(pid=1, rafagas=[(TipoRafaga.CPU, 2)], prioridad=1)
    p2 = crear_proceso(pid=2, rafagas=[(TipoRafaga.CPU, 2)], prioridad=1)

    planificador.agregar_listo(p2)
    planificador.agregar_listo(p1)

    assert planificador.elegir_proximo() is p2


def test_spn_saca_al_proceso_de_la_cola(crear_proceso):
    planificador = SPN()
    p1 = crear_proceso(pid=1)
    p2 = crear_proceso(pid=2)

    planificador.agregar_listo(p1)
    planificador.agregar_listo(p2)

    planificador.elegir_proximo()

    assert planificador.elegir_proximo() is p2


def test_spn_nunca_desaloja(crear_proceso):
    planificador = SPN()
    corriendo = crear_proceso()

    assert planificador.debe_desalojar(corriendo, 100) is None


def test_srtn_elige_por_restante_no_por_duracion(crear_proceso):
    planificador = SRTN()
    p1 = crear_proceso(pid=1, rafagas=[(TipoRafaga.CPU, 5)])
    p2 = crear_proceso(pid=2, rafagas=[(TipoRafaga.CPU, 3)])
    for _ in range(4):
        p1.consumir_tick()  # a p1 le queda 1
    
    planificador.agregar_listo(p2)
    planificador.agregar_listo(p1)

    assert planificador.elegir_proximo() is p1


def test_srtn_desaloja_si_hay_uno_con_menos_restante(crear_proceso):
    planificador = SRTN()
    corriendo = crear_proceso(pid=1, rafagas=[(TipoRafaga.CPU, 5)])
    p2 = crear_proceso(pid=2, rafagas=[(TipoRafaga.CPU, 2)])

    planificador.agregar_listo(p2)

    assert planificador.debe_desalojar(corriendo, 0) == Causa.APROPIACION


def test_srtn_no_desaloja_con_empate(crear_proceso):
    planificador = SRTN()
    corriendo = crear_proceso(pid=1, rafagas=[(TipoRafaga.CPU, 3)])
    p2 = crear_proceso(pid=2, rafagas=[(TipoRafaga.CPU, 3)])

    planificador.agregar_listo(p2)

    assert planificador.debe_desalojar(corriendo, 0) is None


def test_srtn_no_desaloja_con_la_cola_vacia(crear_proceso):
    planificador = SRTN()
    corriendo = crear_proceso()

    assert planificador.debe_desalojar(corriendo, 0) is None


def test_prioridad_elige_la_mayor_prioridad(crear_proceso):
    planificador = Prioridad()
    p1 = crear_proceso(pid=1, prioridad=1)
    p2 = crear_proceso(pid=2, prioridad=10)

    planificador.agregar_listo(p1)
    planificador.agregar_listo(p2)

    assert planificador.elegir_proximo() is p2


def test_prioridad_empate_gana_el_primero_en_llegar(crear_proceso):
    planificador = Prioridad()
    p1 = crear_proceso(pid=1, prioridad=5)
    p2 = crear_proceso(pid=2, prioridad=5)

    planificador.agregar_listo(p2)
    planificador.agregar_listo(p1)

    assert planificador.elegir_proximo() is p2


def test_prioridad_desaloja_si_hay_una_mayor(crear_proceso):
    planificador = Prioridad()
    corriendo = crear_proceso(pid=1, prioridad=1)
    p2 = crear_proceso(pid=2, prioridad=10)

    planificador.agregar_listo(p2)

    assert planificador.debe_desalojar(corriendo, 0) == Causa.APROPIACION


def test_prioridad_no_desaloja_con_empate(crear_proceso):
    planificador = Prioridad()
    corriendo = crear_proceso(pid=1, prioridad=5)
    p2 = crear_proceso(pid=2, prioridad=5)

    planificador.agregar_listo(p2)

    assert planificador.debe_desalojar(corriendo, 0) is None


def test_prioridad_no_desaloja_con_la_cola_vacia(crear_proceso):
    planificador = Prioridad()
    corriendo = crear_proceso()

    assert planificador.debe_desalojar(corriendo, 0) is None