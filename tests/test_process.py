import pytest

from schedsim.process import TipoRafaga, Proceso, EstadoProceso, ResultadoTick, ProcesoTerminadoError, TransicionInvalidaError
from conftest import RAFAGAS_VALIDAS


# CREACIÓN

def test_valores_por_defecto():
    p = Proceso(pid=1, rafagas=list(RAFAGAS_VALIDAS))

    assert p.tiempo_llegada == 0
    assert p.prioridad == 1


def test_nombre_por_defecto_se_deriva_del_pid():
    p = Proceso(pid=1, rafagas=list(RAFAGAS_VALIDAS))

    assert p.nombre == "P1"


def test_nombre_recibido_se_guarda():
    p = Proceso(pid=1, rafagas=list(RAFAGAS_VALIDAS), nombre="A")

    assert p.nombre == "A"


def test_proceso_nuevo_empieza_en_estado_nuevo(crear_proceso):
    p = crear_proceso()

    assert p.estado == EstadoProceso.NUEVO


def test_rafaga_actual_es_la_primera(crear_proceso):
    p = crear_proceso()

    assert p.rafaga_actual.tipo == TipoRafaga.CPU

def test_restante_inicial_es_la_duracion_de_la_primera_rafaga(crear_proceso):
    p = crear_proceso()

    assert p.restante == 4


def test_modificar_la_lista_original_no_afecta_al_proceso(crear_proceso):
    rafagas = list(RAFAGAS_VALIDAS)
    p = crear_proceso(rafagas=rafagas)

    rafagas.append((TipoRafaga.IO, 1))

    assert len(p.rafagas) == 3


def test_guarda_pid_llegada_y_prioridad(crear_proceso):
    p = crear_proceso(pid=3, tiempo_llegada=5, prioridad=10)

    assert p.pid == 3
    assert p.tiempo_llegada == 5
    assert p.prioridad == 10


# VALIDACION


@pytest.mark.parametrize(
    "rafagas, fragmento",
    [
        pytest.param([], "vacía", id="lista-vacia"),
        pytest.param(
            [(TipoRafaga.IO, 3), (TipoRafaga.CPU, 2)],
            "empezar con",
            id="empieza-con-io",
        ),
        pytest.param(
            [(TipoRafaga.CPU, 4), (TipoRafaga.IO, 3)],
            "terminar con",
            id="termina-con-io",
        ),
        pytest.param(
            [(TipoRafaga.CPU, 4), (TipoRafaga.CPU, 2)],
            "alternar",
            id="cpu-seguida-de-cpu",
        ),
        pytest.param(
            [(TipoRafaga.CPU, 4), (TipoRafaga.IO, 3), (TipoRafaga.IO, 1), (TipoRafaga.CPU, 2)],
            "alternar",
            id="io-seguida-de-io",
        ),
        pytest.param(
            [(TipoRafaga.CPU, 0), (TipoRafaga.IO, 3), (TipoRafaga.CPU, 2)],
            "entero mayor que 0",
            id="duracion-cero",
        ),
        pytest.param(
            [(TipoRafaga.CPU, -1), (TipoRafaga.IO, 3), (TipoRafaga.CPU, 2)],
            "entero mayor que 0",
            id="duracion-negativa",
        ),
        pytest.param(
            [(TipoRafaga.CPU, 1.5), (TipoRafaga.IO, 3), (TipoRafaga.CPU, 2)],
            "entero mayor que 0",
            id="duracion-decimal",
        ),
        pytest.param(
            [(TipoRafaga.CPU, "a"), (TipoRafaga.IO, 3), (TipoRafaga.CPU, 2)],
            "no es número",
            id="duracion-no-numero",
        ),
        pytest.param(
            [("CPU", 1), (TipoRafaga.IO, 3), (TipoRafaga.CPU, 2)],
            "tipo",
            id="tipo-no-reconocido",
        ),
        pytest.param(
            [(TipoRafaga.CPU, 1, 3), (TipoRafaga.IO, 3), (TipoRafaga.CPU, 2)],
            "tupla",
            id="tupla-de-3",
        ),
        pytest.param(
            [(TipoRafaga.CPU,), (TipoRafaga.IO, 3), (TipoRafaga.CPU, 2)],
            "tupla",
            id="tupla-de-1",
        ),
        pytest.param(
            [5, (TipoRafaga.IO, 3), (TipoRafaga.CPU, 2)],
            "tupla",
            id="no-es-tupla"
        )
    ],
)
def test_rafagas_invalidas_se_rechazan(crear_proceso, rafagas, fragmento):
    with pytest.raises(ValueError, match=fragmento):
        crear_proceso(rafagas=rafagas)


@pytest.mark.parametrize(
    "campo, valor",
    [
        ("pid", 0), ("pid", -1), ("pid", 1.5), ("pid", None),
        ("tiempo_llegada", -1), ("tiempo_llegada", 2.5), ("tiempo_llegada", None),
        ("prioridad", 0), ("prioridad", 101), ("prioridad", 2.5),
        ("nombre", ""), ("nombre", "    "), ("nombre", 5),
    ],
)
def test_datos_sueltos_invalidos_se_rechazan(crear_proceso, campo, valor):
    with pytest.raises(ValueError, match=campo):
        crear_proceso(**{campo: valor})


@pytest.mark.parametrize(
    "rafagas, esperado",
    [
        ([(TipoRafaga.CPU, 5)], 5),
        ([(TipoRafaga.CPU, 4), (TipoRafaga.IO, 3), (TipoRafaga.CPU, 2)], 6),
    ],
)
def test_tiempo_total_de_cpu_no_cuenta_la_es(crear_proceso, rafagas, esperado):
    assert crear_proceso(rafagas=rafagas).tiempo_cpu_total == esperado


# TICKS


def test_un_tick_baja_en_1_el_restante(crear_proceso):
    # la primera ráfaga es CPU 4, restante = 4
    p = crear_proceso()

    p.consumir_tick()

    assert p.restante == 3


def test_un_tick_que_no_agota_la_rafaga_devuelve_sigue(crear_proceso):
    # CPU 4: después de un tick quedan 3, la ráfaga no se agotó
    p = crear_proceso()

    resultado = p.consumir_tick()

    assert resultado == ResultadoTick.SIGUE


def test_agotar_cpu_seguida_de_es_devuelve_pide_es(crear_proceso):
    # CPU 4, IO 3, CPU 2: en el cuarto tick se agota la primera ráfaga
    p = crear_proceso()

    for _ in range(4):
        resultado = p.consumir_tick()

    assert resultado == ResultadoTick.PIDE_ES
    assert p.rafaga_actual.tipo == TipoRafaga.IO
    assert p.restante == 3


def test_agotar_es_seguida_de_cpu_devuelve_es_completada(crear_proceso):
    # CPU 4, IO 3, CPU 2: en el tick 9 se agota la última ráfaga
    p = crear_proceso()

    for _ in range(7):
        resultado = p.consumir_tick()

    assert resultado == ResultadoTick.ES_COMPLETADA
    assert p.rafaga_actual.tipo == TipoRafaga.CPU
    assert p.restante == 2


def test_agotar_cpu_seguida_de_nada_devuelve_terminado(crear_proceso):
    # CPU 4, IO 3, CPU 2: en el tick 9 se agota la última ráfaga
    p = crear_proceso()

    for _ in range(9):
        resultado = p.consumir_tick()

    assert resultado == ResultadoTick.TERMINADO
    assert p.rafaga_actual.tipo == TipoRafaga.CPU
    assert p.restante == 0


def test_consumir_tick_en_proceso_terminado_lanza_error(crear_proceso):
    p = crear_proceso()
    for _ in range(9):
        p.consumir_tick()

    with pytest.raises(ProcesoTerminadoError):
        p.consumir_tick()


def test_rafaga_de_duracion_1_se_agota_en_un_tick(crear_proceso):
    p = crear_proceso(rafagas=[(TipoRafaga.CPU, 1), (TipoRafaga.IO, 1), (TipoRafaga.CPU, 1)])

    resultado = p.consumir_tick()

    assert resultado == ResultadoTick.PIDE_ES


def test_proceso_con_una_sola__rafaga_termina_al_agotarla(crear_proceso):
    p = crear_proceso(rafagas=[(TipoRafaga.CPU, 5)])

    for _ in range(5):
        resultado = p.consumir_tick()
    
    assert resultado == ResultadoTick.TERMINADO


def test_recorrido_completo_tarda_la_suma_de_las_duraciones(crear_proceso):
    # CPU 4 + IO 3 + CPU 2 = 9 ticks
    p = crear_proceso()
    ticks = 0
    resultado = None

    while resultado != ResultadoTick.TERMINADO and ticks < 100:
        resultado = p.consumir_tick()
        ticks += 1

    assert ticks == 9


# DATOS DERIVADOS


def tert_proceso_recien_creado_no_esta_terminado(crear_proceso):
    p = crear_proceso()

    assert not p.terminado


def test_proceso_que_agota_su_ultima_rafaga_esta_terminado(crear_proceso):
    p = crear_proceso()

    for _ in range(9):
        p.consumir_tick()

    assert p.terminado


def test_cambiar_estado(crear_proceso):
    p = crear_proceso()

    p.cambiar_estado(EstadoProceso.LISTO)

    assert p.estado == EstadoProceso.LISTO


@pytest.mark.parametrize(
    "origen, destino",
    [
        (EstadoProceso.NUEVO, EstadoProceso.LISTO),
        (EstadoProceso.LISTO, EstadoProceso.EJECUTANDO),
        (EstadoProceso.EJECUTANDO, EstadoProceso.LISTO),
        (EstadoProceso.EJECUTANDO, EstadoProceso.BLOQUEADO),
        (EstadoProceso.BLOQUEADO, EstadoProceso.LISTO),
        (EstadoProceso.EJECUTANDO, EstadoProceso.TERMINADO),
    ]
)
def test_transiciones_validas(crear_proceso, origen, destino):
    p = crear_proceso()
    p.estado = origen

    p.cambiar_estado(destino)

    assert p.estado == destino


@pytest.mark.parametrize(
    "origen, destino",
    [
        (EstadoProceso.NUEVO, EstadoProceso.EJECUTANDO),
        (EstadoProceso.LISTO, EstadoProceso.BLOQUEADO),
        (EstadoProceso.LISTO, EstadoProceso.TERMINADO),
        (EstadoProceso.BLOQUEADO, EstadoProceso.EJECUTANDO),
        (EstadoProceso.TERMINADO, EstadoProceso.LISTO),
    ]
)
def test_transiciones_invalidas_se_rechazan(crear_proceso, origen, destino):
    p = crear_proceso()
    p.estado = origen

    with pytest.raises(TransicionInvalidaError, match=destino.name):
        p.cambiar_estado(destino)