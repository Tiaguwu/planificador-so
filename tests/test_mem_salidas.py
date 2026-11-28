from memsim.metricas import Metricas, MetricasTrabajo
from memsim.motor import Evento, TipoEvento
from memsim.particiones import Particion
from memsim.salidas import describir_evento, formatear_eventos, formatear_resultados, formatear_tabla
from memsim.trabajo import Trabajo


def test_describe_la_seleccion_con_su_particion():
    evento = Evento(3, TipoEvento.SELECCION, "A", 2)

    assert describir_evento(evento, "A") == "t=  3 | A | se le asigna la partición 2 (fin de la selección)"


def test_formatear_tabla():
    texto = formatear_tabla((Particion(1, 0, 60, "A"), Particion(2, 60, 40)))

    assert texto.splitlines() == [
        " id   inicio   tamaño  estado",
        "  1        0       60  ocupada (A)",
        "  2       60       40  libre",
    ]


def test_formatear_eventos_agrega_la_tabla_cuando_cambia():
    tabla = (Particion(1, 0, 60, "A"), Particion(2, 60, 40))
    eventos = [Evento(0, TipoEvento.ARRIBO, "A"), Evento(0, TipoEvento.SELECCION, "A", 1, tabla)]

    lineas = formatear_eventos(eventos, [Trabajo("A", 0, 3, 60)]).splitlines()

    assert lineas[0] == "t=  0 | A | arriba al sistema"
    assert lineas[1].startswith("t=  0 | A | se le asigna la partición 1")
    assert lineas[2].strip().startswith("id")
    assert "ocupada (A)" in lineas[3]
    assert len(lineas) == 5


def fila(texto, etiqueta):
    return next(l.split() for l in texto.splitlines() if l.split()[:1] == [etiqueta])


def test_formatear_resultados():
    m = Metricas((MetricasTrabajo("A", 3), MetricasTrabajo("B", 4)), 5, 3.5, 80)

    texto = formatear_resultados(m)

    assert fila(texto, "A") == ["A", "3"]
    assert fila(texto, "B") == ["B", "4"]
    assert fila(texto, "TRt") == ["TRt", "=", "5"]
    assert fila(texto, "TMRt") == ["TMRt", "=", "3.50"]
    assert "Índice de fragmentación externa = 80" in texto