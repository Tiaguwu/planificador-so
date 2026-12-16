import pytest

from memsim.cargador import cargar_archivo
from memsim.estrategias import BestFit, FirstFit, NextFit, WorstFit
from memsim.programa import crear_estrategia, ejecutar_tanda, pedir_memoria
from memsim.trabajo import Trabajo


def respuestas(*textos):
    pendientes = iter(textos)
    return lambda mensaje: next(pendientes)


def test_pedir_memoria_acepta_si_entra_el_trabajo_mas_grande():
    trabajos = [Trabajo("A", 0, 3, 60), Trabajo("B", 1, 2, 80)]

    assert pedir_memoria(trabajos, leer=respuestas("100")) == 100


def test_pedir_memoria_vuelve_a_preguntar_si_es_chica(capsys):
    trabajos = [Trabajo("A", 0, 3, 60), Trabajo("B", 1, 2, 80)]

    memoria = pedir_memoria(trabajos, leer=respuestas("50", "80"))

    assert memoria == 80
    assert "B pide 80" in capsys.readouterr().out


@pytest.mark.parametrize(
    "opcion, clase",
    [("a", FirstFit), ("b", BestFit), ("c", NextFit), ("d", WorstFit)],
)
def test_crear_estrategia(opcion, clase):
    assert type(crear_estrategia(opcion)) is clase


def test_ejecutar_tanda_escribe_los_dos_archivos(tmp_path):
    ruta = tmp_path / "tanda1.txt"
    ruta.write_text("A,0,3,60\nB,1,2,50\n", encoding="utf-8")
    trabajos = cargar_archivo(ruta)

    resultados = ejecutar_tanda(ruta, trabajos, FirstFit(), 100, seleccion=0, carga=0, liberacion=0)

    eventos = (tmp_path / "tanda1_eventos.txt").read_text(encoding="utf-8")
    assert eventos.startswith("t=  0 | A | arriba al sistema")
    assert (tmp_path / "tanda1_resultados.txt").read_text(encoding="utf-8") == resultados
    assert "Índice de fragmentación externa = 120" in resultados