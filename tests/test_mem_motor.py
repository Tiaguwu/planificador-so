import pytest

from memsim.estrategias import FirstFit
from memsim.motor import Motor, TipoEvento
from memsim.particiones import Particion
from memsim.trabajo import Trabajo


def resumen(eventos):
    return [(e.tick, e.tipo.name, e.trabajo, e.particion) for e in eventos]


def test_escenario_1_sin_tiempos_del_so():
    trabajos = [Trabajo("A", 0, 3, 60), Trabajo("B", 1, 2, 50)]
    motor = Motor(trabajos, FirstFit(), 100, seleccion=0, carga=0, liberacion=0)

    eventos = motor.ejecutar()

    assert resumen(eventos) == [
        (0, "ARRIBO", "A", None),
        (0, "SELECCION", "A", 1),
        (0, "CARGA", "A", None),
        (1, "ARRIBO", "B", None),
        (3, "FIN_TRABAJO", "A", None),
        (3, "LIBERACION", "A", None),
        (3, "SELECCION", "B", 1),
        (3, "CARGA", "B", None),
        (5, "FIN_TRABAJO", "B", None),
        (5, "LIBERACION", "B", None),
    ]
    assert motor.fragmentacion == 80


def test_escenario_1_fotos_de_la_tabla():
    trabajos = [Trabajo("A", 0, 3, 60), Trabajo("B", 1, 2, 50)]
    eventos = Motor(trabajos, FirstFit(), 100, seleccion=0, carga=0, liberacion=0).ejecutar()

    fotos = [(e.tick, e.tipo.name, e.tabla) for e in eventos if e.tabla is not None]

    assert fotos == [
        (0, "SELECCION", (Particion(1, 0, 60, "A"), Particion(2, 60, 40))),
        (3, "LIBERACION", (Particion(1, 0, 100),)),
        (3, "SELECCION", (Particion(1, 0, 50, "B"), Particion(3, 50, 50))),
        (5, "LIBERACION", (Particion(1, 0, 100),)),
    ]


def test_escenario_2_con_tiempos_del_so():
    trabajos = [Trabajo("A", 0, 3, 60), Trabajo("B", 1, 2, 50)]
    motor = Motor(trabajos, FirstFit(), 100, seleccion=1, carga=2, liberacion=1)

    eventos = motor.ejecutar()

    assert resumen(eventos) == [
        (0, "ARRIBO", "A", None),
        (1, "SELECCION", "A", 1),
        (1, "ARRIBO", "B", None),
        (3, "CARGA", "A", None),
        (6, "FIN_TRABAJO", "A", None),
        (7, "LIBERACION", "A", None),
        (8, "SELECCION", "B", 1),
        (10, "CARGA", "B", None),
        (12, "FIN_TRABAJO", "B", None),
        (13, "LIBERACION", "B", None),
    ]
    assert motor.fragmentacion == 240


def test_trabajo_mas_grande_que_la_memoria():
    with pytest.raises(ValueError, match="pide 120"):
        Motor([Trabajo("A", 0, 3, 120)], FirstFit(), 100, seleccion=0, carga=0, liberacion=0)


def test_historial_del_escenario_2():
    from memsim.motor import EstadoTrabajo, TipoTarea

    trabajos = [Trabajo("A", 0, 3, 60), Trabajo("B", 1, 2, 50)]
    motor = Motor(trabajos, FirstFit(), 100, seleccion=1, carga=2, liberacion=1)
    motor.ejecutar()

    historial = motor.historial
    assert [r.tick for r in historial] == list(range(13))
    assert [(r.tarea.name if r.tarea else None, r.trabajo_tarea) for r in historial] == [
        ("SELECCION", "A"), ("CARGA", "A"), ("CARGA", "A"),
        (None, None), (None, None), (None, None),
        ("LIBERACION", "A"), ("SELECCION", "B"), ("CARGA", "B"), ("CARGA", "B"),
        (None, None), (None, None),
        ("LIBERACION", "B"),
    ]
    E = EstadoTrabajo
    assert [r.estados["B"] for r in historial] == [
        E.NUEVO, E.EN_ESPERA, E.EN_ESPERA, E.EN_ESPERA, E.EN_ESPERA, E.EN_ESPERA, E.EN_ESPERA,
        E.SELECCIONANDO, E.CARGANDO, E.CARGANDO, E.EN_MEMORIA, E.EN_MEMORIA, E.LIBERANDO,
    ]
    assert historial[1].tabla == (Particion(1, 0, 60, "A"), Particion(2, 60, 40))
    assert historial[7].tabla == (Particion(1, 0, 100),)
