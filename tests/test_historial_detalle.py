from schedsim.motor import Motor
from schedsim.planificador import FCFS, SPN, RoundRobin
from schedsim.process import Proceso, TipoRafaga
from schedsim.web import simular

CPU, ES = TipoRafaga.CPU, TipoRafaga.IO


def tanda():
    return [
        Proceso(pid=1, nombre="A", tiempo_llegada=0, rafagas=[(CPU, 3), (ES, 2), (CPU, 1)]),
        Proceso(pid=2, nombre="B", tiempo_llegada=1, rafagas=[(CPU, 2)]),
        Proceso(pid=3, nombre="C", tiempo_llegada=1, rafagas=[(CPU, 1)]),
    ]


def correr(planificador):
    motor = Motor(tanda(), planificador, tip=0, tfp=0, tcp=0)
    motor.ejecutar()
    return motor.historial


def test_el_historial_guarda_la_cola_de_listos_en_orden():
    historial = correr(FCFS())

    assert [h.cola for h in historial[:5]] == [(), (2, 3), (2, 3), (3,), (3,)]


def test_el_historial_guarda_lo_que_le_falta_a_cada_rafaga():
    h = correr(FCFS())[1]                       # tick 1: A ya corrió 1 de sus 3

    assert h.restantes == {1: 2, 2: 2, 3: 1}
    assert h.rafagas == {1: 0, 2: 0, 3: 0}      # índice de la ráfaga actual


def test_en_la_e_s_el_restante_es_el_de_la_e_s():
    h = correr(FCFS())[3]                       # tick 3: A terminó su CPU y está en E/S

    assert h.rafagas[1] == 1 and h.restantes[1] == 2


def test_el_historial_guarda_cuanto_lleva_en_cpu_el_que_corre():
    historial = correr(RoundRobin(2))

    assert [h.ticks_en_cpu for h in historial[:4]] == [0, 1, 0, 1]


def test_con_spn_la_cola_va_en_orden_de_llegada_y_el_criterio_lo_aplica_el_planificador():
    h = correr(SPN())[1]

    assert h.cola == (2, 3)


def test_la_web_devuelve_cola_restantes_y_rafaga():
    datos = {"procesos": "A,0,2,3,2,1\nB,1,1,2,0,1\nC,1,1,1,0,1", "politica": "a", "tip": 0, "tfp": 0, "tcp": 0}

    tick1 = simular(datos)["historial"][1]
    assert tick1["cola"] == ["B", "C"]
    assert tick1["restantes"] == [2, 2, 1]
    assert tick1["rafaga"] == [0, 0, 0]
    assert tick1["ticks_en_cpu"] == 1


def test_la_web_devuelve_los_datos_de_cada_proceso():
    datos = {"procesos": "A,0,2,3,2,1\nB,1,1,2,0,50", "politica": "a", "tip": 0, "tfp": 0, "tcp": 0}

    assert simular(datos)["procesos"] == [
        {"pid": 1, "nombre": "A", "arribo": 0, "prioridad": 1, "rafagas": [3, 2, 3]},
        {"pid": 2, "nombre": "B", "arribo": 1, "prioridad": 50, "rafagas": [2]},
    ]
