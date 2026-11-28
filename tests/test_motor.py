import pytest
from schedsim.eventos import Evento, TipoEvento, Causa
from schedsim.motor import Motor, UsoCPU, TipoTarea
from schedsim.planificador import FCFS, RoundRobin, SPN, SRTN, Prioridad
from schedsim.process import TipoRafaga, EstadoProceso


def test_un_proceso_sin_tiempos_del_so(crear_proceso):
    p1 = crear_proceso(pid=1, rafagas=[(TipoRafaga.CPU, 3)])
    motor = Motor([p1], FCFS(), tip=0, tfp=0, tcp=0)

    eventos = motor.ejecutar()

    assert eventos == [
        Evento(0, TipoEvento.ARRIBO, 1),
        Evento(0, TipoEvento.ADMITIR, 1),
        Evento(0, TipoEvento.DESPACHAR, 1),
        Evento(3, TipoEvento.LIBERAR, 1),
        Evento(3, TipoEvento.FIN_PROCESO, 1),
    ]


def test_un_proceso_con_tiempos_del_so(crear_proceso):
    p1 = crear_proceso(pid=1, rafagas=[(TipoRafaga.CPU, 3)])
    motor = Motor([p1], FCFS(), tip=1, tfp=1, tcp=1)

    eventos = motor.ejecutar()

    assert eventos == [
        Evento(0, TipoEvento.ARRIBO, 1),
        Evento(1, TipoEvento.ADMITIR, 1),
        Evento(2, TipoEvento.DESPACHAR, 1),
        Evento(5, TipoEvento.LIBERAR, 1),
        Evento(6, TipoEvento.FIN_PROCESO, 1),
    ]


def test_dos_procesos_que_llegan_juntos(crear_proceso):
    p1 = crear_proceso(pid=1, rafagas=[(TipoRafaga.CPU, 2)])
    p2 = crear_proceso(pid=2, rafagas=[(TipoRafaga.CPU, 3)])

    motor = Motor([p1,p2], FCFS(), tip=1, tfp=1, tcp=1)

    eventos = motor.ejecutar()

    assert eventos == [
        Evento(0, TipoEvento.ARRIBO, 1),
        Evento(0, TipoEvento.ARRIBO, 2),
        Evento(1, TipoEvento.ADMITIR, 1),
        Evento(2, TipoEvento.ADMITIR, 2),
        Evento(3, TipoEvento.DESPACHAR, 1),
        Evento(5, TipoEvento.LIBERAR, 1),
        Evento(6, TipoEvento.FIN_PROCESO, 1),
        Evento(7, TipoEvento.DESPACHAR, 2),
        Evento(10, TipoEvento.LIBERAR, 2),
        Evento(11, TipoEvento.FIN_PROCESO, 2),
    ]


def test_un_proceso_con_es(crear_proceso):
    p1 = crear_proceso(pid=1, rafagas=[(TipoRafaga.CPU, 2), (TipoRafaga.IO, 3), (TipoRafaga.CPU, 1)])

    motor = Motor([p1], FCFS(), tip=1, tfp=1, tcp=1)

    eventos = motor.ejecutar()

    assert eventos == [
        Evento(0, TipoEvento.ARRIBO, 1),
        Evento(1, TipoEvento.ADMITIR, 1),
        Evento(2, TipoEvento.DESPACHAR, 1),
        Evento(4, TipoEvento.ESPERAR_EVENTO, 1),
        Evento(7, TipoEvento.OCURRE_EVENTO, 1),
        Evento(7, TipoEvento.ATENCION_INTERRUPCION_ES, 1),
        Evento(8, TipoEvento.DESPACHAR, 1),
        Evento(9, TipoEvento.LIBERAR, 1),
        Evento(10, TipoEvento.FIN_PROCESO, 1),
    ]


def test_un_proceso_llega_mientras_otro_corre(crear_proceso):
    p1 = crear_proceso(pid=1, rafagas=[(TipoRafaga.CPU, 4)], tiempo_llegada=0)
    p2 = crear_proceso(pid=2, rafagas=[(TipoRafaga.CPU, 2)], tiempo_llegada=3)

    motor = Motor([p1,p2], FCFS(), tip=1, tfp=1, tcp=1)

    eventos = motor.ejecutar()

    assert eventos == [
        Evento(0, TipoEvento.ARRIBO, 1),
        Evento(1, TipoEvento.ADMITIR, 1),
        Evento(2, TipoEvento.DESPACHAR, 1),
        Evento(3, TipoEvento.ARRIBO, 2),
        Evento(4, TipoEvento.ADMITIR, 2),
        Evento(7, TipoEvento.LIBERAR, 1),
        Evento(8, TipoEvento.FIN_PROCESO, 1),
        Evento(9, TipoEvento.DESPACHAR, 2),
        Evento(11, TipoEvento.LIBERAR, 2),
        Evento(12, TipoEvento.FIN_PROCESO, 2),
    ]


def test_cpu_desocupada_entre_dos_procesos(crear_proceso):
    p1 = crear_proceso(pid=1, rafagas=[(TipoRafaga.CPU, 2)], tiempo_llegada=0)
    p2 = crear_proceso(pid=2, rafagas=[(TipoRafaga.CPU, 1)], tiempo_llegada=7)

    motor = Motor([p1,p2], FCFS(), tip=1, tfp=1, tcp=1)

    eventos = motor.ejecutar()

    assert eventos == [
        Evento(0, TipoEvento.ARRIBO, 1),
        Evento(1, TipoEvento.ADMITIR, 1),
        Evento(2, TipoEvento.DESPACHAR, 1),
        Evento(4, TipoEvento.LIBERAR, 1),
        Evento(5, TipoEvento.FIN_PROCESO, 1),
        Evento(7, TipoEvento.ARRIBO, 2),
        Evento(8, TipoEvento.ADMITIR, 2),
        Evento(9, TipoEvento.DESPACHAR, 2),
        Evento(10, TipoEvento.LIBERAR, 2),
        Evento(11, TipoEvento.FIN_PROCESO, 2),
    ]


def test_rr_dos_procesos_se_alternan(crear_proceso):
    p1 = crear_proceso(pid=1, rafagas=[(TipoRafaga.CPU, 3)])
    p2 = crear_proceso(pid=2, rafagas=[(TipoRafaga.CPU, 2)])

    motor = Motor([p1,p2], RoundRobin(2), tip=0, tfp=0, tcp=0)

    eventos = motor.ejecutar()

    assert eventos == [
        Evento(0, TipoEvento.ARRIBO, 1),
        Evento(0, TipoEvento.ADMITIR, 1),
        Evento(0, TipoEvento.ARRIBO, 2),
        Evento(0, TipoEvento.ADMITIR, 2),
        Evento(0, TipoEvento.DESPACHAR, 1),
        Evento(2, TipoEvento.TIEMPO_AGOTADO, 1, Causa.QUANTUM),
        Evento(2, TipoEvento.DESPACHAR, 2),
        Evento(4, TipoEvento.LIBERAR, 2),
        Evento(4, TipoEvento.FIN_PROCESO, 2),
        Evento(4, TipoEvento.DESPACHAR, 1),
        Evento(5, TipoEvento.LIBERAR, 1),
        Evento(5, TipoEvento.FIN_PROCESO, 1),
    ]


def test_rr_un_solo_proceso_vuelve_con_tcp(crear_proceso):
    p1 = crear_proceso(pid=1, rafagas=[(TipoRafaga.CPU, 3)])

    motor = Motor([p1], RoundRobin(2), tip=0, tfp=0, tcp=1)

    eventos = motor.ejecutar()
    
    assert eventos == [
        Evento(0, TipoEvento.ARRIBO, 1),
        Evento(0, TipoEvento.ADMITIR, 1),
        Evento(1, TipoEvento.DESPACHAR, 1),
        Evento(3, TipoEvento.TIEMPO_AGOTADO, 1, Causa.QUANTUM),
        Evento(4, TipoEvento.DESPACHAR, 1),
        Evento(5, TipoEvento.LIBERAR, 1),
        Evento(5, TipoEvento.FIN_PROCESO, 1),
    ]


def test_spn_varios_procesos_esperando(crear_proceso):
    p1 = crear_proceso(pid=1, rafagas=[(TipoRafaga.CPU, 3)], tiempo_llegada=0)
    p2 = crear_proceso(pid=2, rafagas=[(TipoRafaga.CPU, 4)], tiempo_llegada=1)
    p3 = crear_proceso(pid=3, rafagas=[(TipoRafaga.CPU, 1)], tiempo_llegada=2)

    motor = Motor([p1,p2,p3], SPN(), tip=0, tfp=0, tcp=0)

    eventos = motor.ejecutar()

    assert eventos == [
        Evento(0, TipoEvento.ARRIBO, 1),
        Evento(0, TipoEvento.ADMITIR, 1),
        Evento(0, TipoEvento.DESPACHAR, 1),
        Evento(1, TipoEvento.ARRIBO, 2),
        Evento(1, TipoEvento.ADMITIR, 2),
        Evento(2, TipoEvento.ARRIBO, 3),
        Evento(2, TipoEvento.ADMITIR, 3),
        Evento(3, TipoEvento.LIBERAR, 1),
        Evento(3, TipoEvento.FIN_PROCESO, 1),
        Evento(3, TipoEvento.DESPACHAR, 3),
        Evento(4, TipoEvento.LIBERAR, 3),
        Evento(4, TipoEvento.FIN_PROCESO, 3),
        Evento(4, TipoEvento.DESPACHAR, 2),
        Evento(8, TipoEvento.LIBERAR, 2),
        Evento(8, TipoEvento.FIN_PROCESO, 2),
    ]


def test_srtn_proceso_mas_corto_desaloja_al_que_corre(crear_proceso):
    p1 = crear_proceso(pid=1, rafagas=[(TipoRafaga.CPU, 5)])
    p2 = crear_proceso(pid=2, rafagas=[(TipoRafaga.CPU, 2)], tiempo_llegada=2)

    motor = Motor([p1,p2], SRTN(), tip=0, tfp=0, tcp=0)

    eventos = motor.ejecutar()

    assert eventos == [
        Evento(0, TipoEvento.ARRIBO, 1),
        Evento(0, TipoEvento.ADMITIR, 1),
        Evento(0, TipoEvento.DESPACHAR, 1),
        Evento(2, TipoEvento.ARRIBO, 2),
        Evento(2, TipoEvento.ADMITIR, 2),
        Evento(2, TipoEvento.TIEMPO_AGOTADO, 1, Causa.APROPIACION),
        Evento(2, TipoEvento.DESPACHAR, 2),
        Evento(4, TipoEvento.LIBERAR, 2),
        Evento(4, TipoEvento.FIN_PROCESO, 2),
        Evento(4, TipoEvento.DESPACHAR, 1),
        Evento(7, TipoEvento.LIBERAR, 1),
        Evento(7, TipoEvento.FIN_PROCESO, 1),
    ]


def test_prioridad_mayor_desaloja_al_que_corre(crear_proceso):
    p1 = crear_proceso(pid=1, rafagas=[(TipoRafaga.CPU, 4)], prioridad=1)
    p2 = crear_proceso(pid=2, rafagas=[(TipoRafaga.CPU, 2)], prioridad=10, tiempo_llegada=1)
    motor = Motor([p1, p2], Prioridad(), tip=0, tfp=0, tcp=0)

    eventos = motor.ejecutar()

    assert eventos == [
        Evento(0, TipoEvento.ARRIBO, 1),
        Evento(0, TipoEvento.ADMITIR, 1),
        Evento(0, TipoEvento.DESPACHAR, 1),
        Evento(1, TipoEvento.ARRIBO, 2),
        Evento(1, TipoEvento.ADMITIR, 2),
        Evento(1, TipoEvento.TIEMPO_AGOTADO, 1, Causa.APROPIACION),
        Evento(1, TipoEvento.DESPACHAR, 2),
        Evento(3, TipoEvento.LIBERAR, 2),
        Evento(3, TipoEvento.FIN_PROCESO, 2),
        Evento(3, TipoEvento.DESPACHAR, 1),
        Evento(6, TipoEvento.LIBERAR, 1),
        Evento(6, TipoEvento.FIN_PROCESO, 1),
    ]


@pytest.mark.parametrize(
    "hasta, esperado",
    [
        (0, EstadoProceso.NUEVO),
        (1, EstadoProceso.LISTO),
        (2, EstadoProceso.EJECUTANDO),
        (4, EstadoProceso.BLOQUEADO),
        (6, EstadoProceso.BLOQUEADO),
        (7, EstadoProceso.LISTO),
        (8, EstadoProceso.EJECUTANDO),
        (9, EstadoProceso.TERMINADO),
    ]
)
def test_estado_de_un_proceso_con_es(crear_proceso, hasta, esperado):
    p1 = crear_proceso(pid=1, rafagas=[(TipoRafaga.CPU, 2), (TipoRafaga.IO, 3), (TipoRafaga.CPU, 1)])
    motor = Motor([p1], FCFS(), tip=1, tfp=1, tcp=1)

    motor.ejecutar(hasta=hasta)

    assert p1.estado == esperado


def test_estado_tras_tiempo_agotado(crear_proceso):
    p1 = crear_proceso(pid=1, rafagas=[(TipoRafaga.CPU, 3)])
    p2 = crear_proceso(pid=2, rafagas=[(TipoRafaga.CPU, 2)])
    motor = Motor([p1, p2], RoundRobin(2), tip=0, tfp=0, tcp=0)

    motor.ejecutar(hasta=2)

    assert p1.estado == EstadoProceso.LISTO
    assert p2.estado == EstadoProceso.EJECUTANDO


def test_al_terminar_todos_estan_terminados(crear_proceso):
    p1 = crear_proceso(pid=1, rafagas=[(TipoRafaga.CPU, 2)])
    p2 = crear_proceso(pid=2, rafagas=[(TipoRafaga.CPU, 1)], tiempo_llegada=5)

    Motor([p1, p2], FCFS(), tip=1, tfp=1, tcp=1).ejecutar()

    assert p1.estado == EstadoProceso.TERMINADO
    assert p2.estado == EstadoProceso.TERMINADO


def test_historial_de_un_proceso_con_es(crear_proceso):
    p1 = crear_proceso(pid=1, rafagas=[(TipoRafaga.CPU, 2), (TipoRafaga.IO, 3), (TipoRafaga.CPU, 1)])
    motor = Motor([p1], FCFS(), tip=1, tfp=1, tcp=1)

    motor.ejecutar()

    historial = motor.historial
    assert [r.tick for r in historial] == list(range(10))
    assert [(r.cpu, r.pid, r.tarea) for r in historial] == [
        (UsoCPU.SO, 1, TipoTarea.TIP),
        (UsoCPU.SO, 1, TipoTarea.TCP),
        (UsoCPU.PROCESO, 1, None),
        (UsoCPU.PROCESO, 1, None),
        (UsoCPU.DESOCUPADA, None, None),
        (UsoCPU.DESOCUPADA, None, None),
        (UsoCPU.DESOCUPADA, None, None),
        (UsoCPU.SO, 1, TipoTarea.TCP),
        (UsoCPU.PROCESO, 1, None),
        (UsoCPU.SO, 1, TipoTarea.TFP),
    ]
    assert [r.estados[1] for r in historial] == [
        EstadoProceso.NUEVO,
        EstadoProceso.LISTO,
        EstadoProceso.EJECUTANDO,
        EstadoProceso.EJECUTANDO,
        EstadoProceso.BLOQUEADO,
        EstadoProceso.BLOQUEADO,
        EstadoProceso.BLOQUEADO,
        EstadoProceso.LISTO,
        EstadoProceso.EJECUTANDO,
        EstadoProceso.TERMINADO,
    ]