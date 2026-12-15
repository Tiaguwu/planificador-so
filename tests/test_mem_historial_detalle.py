from memsim.estrategias import FirstFit
from memsim.motor import Motor, TipoEvento
from memsim.particiones import Particion
from memsim.trabajo import Trabajo
from memsim.web import simular


def motor_escenario_1():
    trabajos = [Trabajo("A", 0, 3, 60), Trabajo("B", 1, 2, 50)]
    motor = Motor(trabajos, FirstFit(), 100, seleccion=0, carga=0, liberacion=0)
    motor.ejecutar()
    return motor


def test_historial_guarda_la_cola_de_espera():
    historial = motor_escenario_1().historial

    assert [r.cola for r in historial] == [(), ("B",), ("B",), (), ()]


def test_historial_guarda_lo_que_le_falta_a_cada_trabajo_en_memoria():
    historial = motor_escenario_1().historial

    assert [r.restantes for r in historial] == [
        {"A": 3}, {"A": 2}, {"A": 1}, {"B": 2}, {"B": 1},
    ]


def test_la_seleccion_guarda_los_huecos_que_habia_antes_de_elegir():
    trabajos = [Trabajo("A", 0, 3, 60), Trabajo("B", 1, 2, 30)]
    eventos = Motor(trabajos, FirstFit(), 100, seleccion=0, carga=0, liberacion=0).ejecutar()

    selecciones = [e for e in eventos if e.tipo == TipoEvento.SELECCION]

    assert selecciones[0].huecos == (Particion(1, 0, 100),)
    assert selecciones[1].huecos == (Particion(2, 60, 40),)
    assert all(e.huecos is None for e in eventos if e.tipo != TipoEvento.SELECCION)


def test_web_devuelve_cola_restantes_y_huecos():
    datos = {"trabajos": "A,0,3,60\nB,1,2,50", "memoria": 100, "estrategia": "a",
             "seleccion": 0, "carga": 0, "liberacion": 0}

    resultado = simular(datos)

    assert resultado["historial"][1]["cola"] == ["B"]
    assert resultado["historial"][1]["restantes"] == [2, None]
    seleccion_b = [e for e in resultado["eventos"] if e["tipo"] == "SELECCION"][1]
    assert seleccion_b["huecos"] == [{"id": 1, "inicio": 0, "tamanio": 100, "trabajo": None}]
    assert resultado["eventos"][0]["huecos"] is None
