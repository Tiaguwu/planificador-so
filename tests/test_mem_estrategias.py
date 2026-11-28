import pytest

from memsim.estrategias import BestFit, Estrategia, FirstFit, NextFit, WorstFit
from memsim.particiones import TablaParticiones


@pytest.fixture
def tabla_con_huecos():
    """Memoria de 100 con tres huecos: 20 en la dirección 10 (id 2),
    30 en la 40 (id 4) y 20 en la 80 (id 6)."""
    tabla = TablaParticiones(100)
    for id_particion, trabajo, tamanio in [
        (1, "A", 10), (2, "B", 20), (3, "C", 10), (4, "D", 30), (5, "E", 10), (6, "F", 20),
    ]:
        tabla.asignar(id_particion, trabajo, tamanio)
    for trabajo in ["B", "D", "F"]:
        tabla.liberar(trabajo)
    return tabla


def test_la_estrategia_base_no_se_puede_instanciar():
    with pytest.raises(TypeError):
        Estrategia()


def test_first_fit_elige_el_primer_hueco_que_alcanza(tabla_con_huecos):
    assert FirstFit().elegir(tabla_con_huecos.particiones, 25) == 4


def test_best_fit_elige_el_hueco_mas_chico_que_alcanza(tabla_con_huecos):
    assert BestFit().elegir(tabla_con_huecos.particiones, 25) == 4
    assert BestFit().elegir(tabla_con_huecos.particiones, 15) == 2  # empate 20 y 20: menor dirección


def test_worst_fit_elige_el_hueco_mas_grande(tabla_con_huecos):
    assert WorstFit().elegir(tabla_con_huecos.particiones, 5) == 4


def test_worst_fit_desempata_por_menor_direccion():
    tabla = TablaParticiones(100)
    tabla.asignar(1, "X", 10)
    tabla.asignar(2, "Y", 40)
    tabla.asignar(3, "W", 10)
    tabla.liberar("Y")
    # huecos de 40: en la dirección 10 (id 2) y en la 60 (id 4)

    assert WorstFit().elegir(tabla.particiones, 5) == 2


@pytest.mark.parametrize("estrategia", [FirstFit, BestFit, WorstFit, NextFit])
def test_si_no_alcanza_ningun_hueco_devuelve_none(tabla_con_huecos, estrategia):
    assert estrategia().elegir(tabla_con_huecos.particiones, 31) is None


def test_next_fit_sigue_desde_la_ultima_asignada(tabla_con_huecos):
    estrategia = NextFit()

    assert estrategia.elegir(tabla_con_huecos.particiones, 15) == 2
    assert estrategia.elegir(tabla_con_huecos.particiones, 15) == 4
    assert estrategia.elegir(tabla_con_huecos.particiones, 15) == 6


def test_next_fit_da_la_vuelta(tabla_con_huecos):
    estrategia = NextFit()
    estrategia.elegir(tabla_con_huecos.particiones, 15)   # id 2
    estrategia.elegir(tabla_con_huecos.particiones, 15)   # id 4
    estrategia.elegir(tabla_con_huecos.particiones, 15)   # id 6

    assert estrategia.elegir(tabla_con_huecos.particiones, 15) == 2


def test_next_fit_sigue_desde_la_particion_unida():
    tabla = TablaParticiones(100)
    estrategia = NextFit()
    tabla.asignar(estrategia.elegir(tabla.particiones, 30), "A", 30)   # id 1, dirección 0
    tabla.asignar(estrategia.elegir(tabla.particiones, 30), "B", 30)   # id 2, dirección 30
    tabla.asignar(3, "C", 10)                                          # id 3, dirección 60
    tabla.liberar("A")
    tabla.liberar("B")
    # A y B se unen en la id 1 (0..60); C sigue en la id 3 y queda libre la id 4 (70..100)

    # B (dirección 30) quedó dentro de la id 1: se sigue desde la id 3, que está ocupada, y se elige la id 4
    assert estrategia.elegir(tabla.particiones, 10) == 4