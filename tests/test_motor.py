from schedsim.eventos import Evento, TipoEvento
from schedsim.motor import Motor
from schedsim.planificador import FCFS
from schedsim.process import TipoRafaga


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