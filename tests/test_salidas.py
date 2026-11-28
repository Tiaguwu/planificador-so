from schedsim.eventos import Causa, Evento, TipoEvento
from schedsim.salidas import describir_evento, formatear_eventos


def test_describe_un_evento_comun():
    evento = Evento(3, TipoEvento.DESPACHAR, 1)

    assert describir_evento(evento, "P1") == (
        "t=  3 | P1 | es despachado (fin del TCP): Listo → Ejecutando"
    )


def test_tiempo_agotado_distingue_la_causa():
    por_quantum = Evento(5, TipoEvento.TIEMPO_AGOTADO, 1, Causa.QUANTUM)
    por_apropiacion = Evento(5, TipoEvento.TIEMPO_AGOTADO, 1, Causa.APROPIACION)

    assert "quantum" in describir_evento(por_quantum, "P1")
    assert "apropiación" in describir_evento(por_apropiacion, "P1")


def test_el_tick_se_alinea_a_la_derecha():
    assert describir_evento(Evento(3, TipoEvento.ARRIBO, 1), "P1").startswith("t=  3 |")
    assert describir_evento(Evento(12, TipoEvento.ARRIBO, 1), "P1").startswith("t= 12 |")


def test_formatear_eventos_alinea_los_nombres(crear_proceso):
    largo = crear_proceso(pid=1, nombre="Largo")
    corto = crear_proceso(pid=2, nombre="B")
    eventos = [Evento(0, TipoEvento.ARRIBO, 1), Evento(0, TipoEvento.ARRIBO, 2)]

    texto = formatear_eventos(eventos, [largo, corto])

    assert texto == (
        "t=  0 | Largo | arriba al sistema\n"
        "t=  0 | B     | arriba al sistema\n"
    )