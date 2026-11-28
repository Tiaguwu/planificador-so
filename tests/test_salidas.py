from schedsim.eventos import Causa, Evento, TipoEvento
from schedsim.salidas import describir_evento, formatear_eventos
from schedsim.metricas import Metricas, MetricasProceso
from schedsim.salidas import formatear_resultados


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


def fila(texto, etiqueta):
    """Devuelve las palabras de la línea que empieza con esa etiqueta."""
    return next(
        linea.split() for linea in texto.splitlines() if linea.split()[:1] == [etiqueta]
    )


METRICAS = Metricas(
    procesos=(
        MetricasProceso("P1", 6, 3.0, 2),
        MetricasProceso("B", 11, 11 / 3, 5),
    ),
    retorno_tanda=11,
    retorno_medio=8.5,
    cpu_desocupada=0,
    cpu_so=6,
    cpu_procesos=5,
)


def test_resultados_una_fila_por_proceso():
    texto = formatear_resultados(METRICAS)

    assert fila(texto, "P1") == ["P1", "6", "3.00", "2"]
    assert fila(texto, "B") == ["B", "11", "3.67", "5"]


def test_resultados_tanda_y_cpu():
    texto = formatear_resultados(METRICAS)

    assert fila(texto, "TRt") == ["TRt", "=", "11"]
    assert fila(texto, "TMRt") == ["TMRt", "=", "8.50"]
    assert fila(texto, "Desocupada") == ["Desocupada", "0", "ticks", "0.00", "%"]
    assert fila(texto, "SO") == ["SO", "6", "ticks", "54.55", "%"]
    assert fila(texto, "Procesos") == ["Procesos", "5", "ticks", "45.45", "%"]