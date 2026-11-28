import pytest

from schedsim.cargador import cargar_archivo
from schedsim.planificador import FCFS, SPN, SRTN, Prioridad, RoundRobin
from schedsim.programa import crear_planificador, ejecutar_tanda, pedir_entero


def respuestas(*textos):
    """Simula a alguien que escribe estos textos, uno por cada pregunta."""
    pendientes = iter(textos)
    return lambda mensaje: next(pendientes)


def test_pedir_entero_devuelve_el_valor():
    assert pedir_entero("TIP: ", 0, leer=respuestas("3")) == 3


def test_pedir_entero_vuelve_a_preguntar_si_es_invalido():
    assert pedir_entero("TIP: ", 0, leer=respuestas("abc", "-1", "3")) == 3


@pytest.mark.parametrize(
    "opcion, clase",
    [("a", FCFS), ("b", Prioridad), ("d", SPN), ("e", SRTN)],
)
def test_crear_planificador(opcion, clase):
    assert type(crear_planificador(opcion)) is clase


def test_crear_planificador_round_robin_con_quantum():
    planificador = crear_planificador("c", 4)

    assert type(planificador) is RoundRobin
    assert planificador.quantum == 4


def test_ejecutar_tanda_escribe_los_dos_archivos(tmp_path):
    ruta = tmp_path / "tanda1.txt"
    ruta.write_text("P1,0,1,3,0,1\n", encoding="utf-8")
    procesos = cargar_archivo(ruta)

    resultados = ejecutar_tanda(ruta, procesos, FCFS(), tip=0, tfp=0, tcp=0)

    eventos = (tmp_path / "tanda1_eventos.txt").read_text(encoding="utf-8")
    assert eventos.startswith("t=  0 | P1 | arriba al sistema")
    assert (tmp_path / "tanda1_resultados.txt").read_text(encoding="utf-8") == resultados