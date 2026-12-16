"""ME-11: la fragmentación externa se cuenta desde que entra a memoria el primer trabajo
hasta que entra el último: en cada intervalo de ese tramo se suma la memoria libre."""
from memsim.estrategias import FirstFit
from memsim.motor import Motor
from memsim.trabajo import Trabajo


def fragmentacion(trabajos, memoria=100, seleccion=0, carga=0, liberacion=0):
    motor = Motor(trabajos, FirstFit(), memoria, seleccion=seleccion, carga=carga, liberacion=liberacion)
    motor.ejecutar()
    return motor.fragmentacion


def test_cuenta_desde_que_entra_el_primero_hasta_que_entra_el_ultimo():
    # A entra en 0 y B recién en 3: los intervalos 0, 1 y 2 tienen 40 libres cada uno
    assert fragmentacion([Trabajo("A", 0, 3, 60), Trabajo("B", 1, 2, 50)]) == 120


def test_todos_llegan_en_0_y_entran_de_a_uno():
    # Como en la práctica: A entra en 0 (quedan 80 libres) y B en 1 (quedan 60); C entra en 2
    trabajos = [Trabajo("A", 0, 3, 20), Trabajo("B", 0, 3, 20), Trabajo("C", 0, 3, 20)]
    assert fragmentacion(trabajos) == 80 + 60


def test_si_entra_uno_solo_no_hay_fragmentacion():
    assert fragmentacion([Trabajo("A", 2, 3, 60)]) == 0


def test_con_tiempos_del_so_entra_cuando_recibe_su_particion():
    # A recibe su partición en 1 y B en 8: intervalos 1 a 6 con 40 libres (A ocupa 60)
    # y el 7 con 100 libres (A ya se liberó y el SO está eligiendo la partición de B)
    trabajos = [Trabajo("A", 0, 3, 60), Trabajo("B", 1, 2, 50)]
    assert fragmentacion(trabajos, seleccion=1, carga=2, liberacion=1) == 6 * 40 + 100
