"""Particiones fijas (ME-30): TP 4, ejercicio 7.

Particiones (en K): P1 de 30 en 40, P2 de 40 en 70, P3 de 60 en 110 y P4 de 30 en 170.
Trabajos (memoria, tiempo en memoria), todos presentes al empezar, en estricto orden de llegada:
T1 20/7, T2 30/15, T3 40/5, T4 40/5, T5 30/5, T6 30/4, T7 20/5, T8 30/3.
Overhead 0, pero los trabajos se cargan de a uno (ME-29).

First-Fit, a mano: T1→P1 (0), T2→P2 (1), T3→P3 (2); T4 (40) no entra en P4 y espera.
En 7 se liberan P1 y P3: T4→P3 (7), T5→P1 (8), T6→P4 (9); T7 espera hasta 12 (P3) y T8 hasta 13 (P1).
Externa, mientras hay trabajos esperando (de 0 a 12, ME-11):
  particiones libres: 130 + 90 + 5×30 + 60 + 30 = 460
Interna, todo el tiempo que cada trabajo está en su partición (ME-31):
  desperdicio × tiempo: T1 10×7 + T2 10×15 + T3 20×5 + T4 20×5 + T7 40×5 = 620
  (T5, T6 y T8 llenan su partición justo)
"""

import pytest

from memsim.estrategias import BestFit, FirstFit, NextFit, WorstFit
from memsim.fijas import MotorFijo, TablaFija
from memsim.metricas import calcular_metricas
from memsim.motor import TipoEvento
from memsim.trabajo import Trabajo
from memsim.web import comparar, simular

PARTICIONES = [(30, 40), (40, 70), (60, 110), (30, 170)]          # (tamaño, inicio)
TANDA = [("T1", 20, 7), ("T2", 30, 15), ("T3", 40, 5), ("T4", 40, 5),
         ("T5", 30, 5), ("T6", 30, 4), ("T7", 20, 5), ("T8", 30, 3)]
TRABAJOS = [Trabajo(n, 0, d, m) for n, m, d in TANDA]


def motor(estrategia=FirstFit):
    return MotorFijo(TRABAJOS, estrategia(), PARTICIONES, seleccion=0, carga=0, liberacion=0)


# ---------- Tabla de particiones fijas ----------

def test_la_tabla_empieza_con_las_particiones_dadas_y_libres():
    tabla = TablaFija(PARTICIONES)
    assert [(p.id, p.inicio, p.tamanio, p.libre) for p in tabla.particiones] == [
        (1, 40, 30, True), (2, 70, 40, True), (3, 110, 60, True), (4, 170, 30, True)]


def test_asignar_no_parte_la_particion_y_lo_que_sobra_es_interna():
    tabla = TablaFija(PARTICIONES)
    tabla.asignar(3, "T3", 40)
    assert len(tabla.particiones) == 4
    assert tabla.particiones[2].trabajo == "T3" and tabla.particiones[2].tamanio == 60
    assert tabla.interna() == 20
    assert tabla.libre() == 30 + 40 + 30


def test_liberar_no_une_con_las_vecinas():
    tabla = TablaFija(PARTICIONES)
    tabla.asignar(1, "A", 30)
    tabla.liberar("A")
    assert [p.tamanio for p in tabla.particiones] == [30, 40, 60, 30]
    assert tabla.interna() == 0


def test_sin_inicio_van_seguidas_desde_0():
    assert [p.inicio for p in TablaFija([(30, None), (40, None)]).particiones] == [0, 30]


@pytest.mark.parametrize("particiones, fragmento", [
    ([], "particiones"),
    ([(0, 0)], "tamaño"),
    ([(30, 0), (40, 20)], "se superponen"),
])
def test_tabla_invalida(particiones, fragmento):
    with pytest.raises(ValueError, match=fragmento):
        TablaFija(particiones)


@pytest.mark.parametrize("asignacion, fragmento", [((1, "B", 40), "tiene 30"), ((9, "B", 10), "no existe")])
def test_asignar_invalido(asignacion, fragmento):
    tabla = TablaFija(PARTICIONES)
    with pytest.raises(ValueError, match=fragmento):
        tabla.asignar(*asignacion)


# ---------- Motor ----------

def test_tp4_ej7_first_fit_selecciones():
    eventos = motor().ejecutar()
    selecciones = [(e.trabajo, e.particion, e.tick) for e in eventos if e.tipo == TipoEvento.SELECCION]
    assert selecciones == [("T1", 1, 0), ("T2", 2, 1), ("T3", 3, 2), ("T4", 3, 7),
                           ("T5", 1, 8), ("T6", 4, 9), ("T7", 3, 12), ("T8", 1, 13)]


def test_tp4_ej7_first_fit_fragmentacion():
    m = motor()
    m.ejecutar()
    assert m.fragmentacion == 460                  # externa
    assert m.fragmentacion_interna == 620
    assert m.fragmentacion_total == 1080            # el índice del ejercicio: interna + externa


def test_la_interna_sigue_contando_despues_de_que_entra_el_ultimo():
    # B entra en 1 y está 4 ticks en su partición de 50 pidiendo 40; C entra en 3 (cuando sale A).
    # La interna de B cuenta los 4 ticks (10 × 4), no solo los 2 anteriores a que entre C.
    trabajos = [Trabajo("A", 0, 3, 50), Trabajo("B", 0, 4, 40), Trabajo("C", 0, 4, 50)]
    m = MotorFijo(trabajos, FirstFit(), [(50, 0), (50, 50)], seleccion=0, carga=0, liberacion=0)
    m.ejecutar()
    assert m.fragmentacion_interna == 40


def test_tp4_ej7_first_fit_retornos():
    m = motor()
    metricas = calcular_metricas(m.ejecutar(), TRABAJOS, m.fragmentacion)
    assert metricas.retorno_tanda == 17
    assert [x.retorno for x in metricas.trabajos] == [7, 16, 7, 12, 13, 13, 17, 16]


@pytest.mark.parametrize("estrategia", [FirstFit, BestFit, NextFit, WorstFit])
def test_las_cuatro_estrategias_terminan_y_nunca_parten(estrategia):
    m = motor(estrategia)
    eventos = m.ejecutar()
    for e in eventos:
        if e.tabla is not None:
            assert [p.tamanio for p in e.tabla] == [30, 40, 60, 30]
    assert m.fragmentacion_interna >= 0


def test_un_trabajo_que_no_entra_en_ninguna_particion_se_rechaza():
    with pytest.raises(ValueError, match="partición más grande"):
        MotorFijo([Trabajo("X", 0, 1, 70)], FirstFit(), PARTICIONES, seleccion=0, carga=0, liberacion=0)


# ---------- Web ----------

DATOS = {"tipo": "fija", "particiones": "30, 40\n40, 70\n60, 110\n30, 170",
         "trabajos": "\n".join(f"{n},0,{d},{m}" for n, m, d in TANDA),
         "estrategia": "a", "seleccion": 0, "carga": 0, "liberacion": 0}


def test_web_simula_particiones_fijas():
    r = simular(DATOS)
    assert r["tipo"] == "fija"
    assert r["particiones"] == [{"id": 1, "inicio": 40, "tamanio": 30, "trabajo": None},
                                {"id": 2, "inicio": 70, "tamanio": 40, "trabajo": None},
                                {"id": 3, "inicio": 110, "tamanio": 60, "trabajo": None},
                                {"id": 4, "inicio": 170, "tamanio": 30, "trabajo": None}]
    assert r["metricas"]["fragmentacion"] == 460
    assert r["fragmentacion_interna"] == 620 and r["fragmentacion_total"] == 1080
    assert r["memoria"] == 200                     # la última partición termina en 170 + 30


def test_web_dinamica_sigue_igual():
    r = simular({**{k: v for k, v in DATOS.items() if k not in ("tipo", "particiones")}, "memoria": 130})
    assert r["tipo"] == "dinamica" and r["fragmentacion_interna"] == 0


def test_web_compara_las_cuatro_con_fijas():
    filas = comparar(DATOS)["comparacion"]
    assert len(filas) == 4
    ff = next(f for f in filas if f["estrategia"] == "a")
    assert (ff["fragmentacion"], ff["fragmentacion_interna"], ff["fragmentacion_total"]) == (460, 620, 1080)


@pytest.mark.parametrize("cambio, fragmento", [
    ({"particiones": ""}, "particiones"),
    ({"particiones": "30, x"}, "partición 1"),
    ({"particiones": "30, 0\n40, 20"}, "se superponen"),
    ({"particiones": "10\n10"}, "partición más grande"),
    ({"tipo": "otra"}, "tipo"),
])
def test_web_errores_de_particiones_fijas(cambio, fragmento):
    r = simular({**DATOS, **cambio})
    assert list(r) == ["error"] and fragmento in r["error"]
