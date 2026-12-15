import pytest
from schedsim.planificador import PorCriterio, Prioridad, SRTN
from schedsim.eventos import Causa
from schedsim.motor import Motor
from schedsim.process import Proceso, TipoRafaga as T

def c(pid, prio, cpu=3, ll=0):
    return Proceso(pid=pid, rafagas=[(T.CPU, cpu)], prioridad=prio, tiempo_llegada=ll)

def test_abs():
    with pytest.raises(TypeError):
        PorCriterio()

def test_srtn_sigue():
    p1 = c(1,1,5); p2 = c(2,1,3)
    for _ in range(4): p1.consumir_tick()
    s = SRTN(); s.agregar_listo(p2); s.agregar_listo(p1)
    assert s.elegir_proximo() is p1

def test_elige():
    s = Prioridad(); p1 = c(1,1); p2 = c(2,10)
    s.agregar_listo(p1); s.agregar_listo(p2)
    assert s.elegir_proximo() is p2

def test_desaloja():
    s = Prioridad(); s.agregar_listo(c(2,10))
    assert s.debe_desalojar(c(1,1), 0) == Causa.APROPIACION
    s2 = Prioridad(); s2.agregar_listo(c(2,5))
    assert s2.debe_desalojar(c(1,5), 0) is None

def test_motor():
    p1 = c(1,1,4); p2 = c(2,10,2,ll=1)
    ev = Motor([p1,p2], Prioridad(), tip=0, tfp=0, tcp=0).ejecutar()
    for e in ev: print(e.tick, e.tipo.name, e.pid, e.causa)
