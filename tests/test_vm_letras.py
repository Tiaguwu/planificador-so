"""Páginas con letras (VM-38): TP 5, ejercicio 3 (A B C D A B E A B C D E con FIFO)."""

import pytest

from vmsim.algoritmos import fifo, lru
from vmsim.modelo import Referencia, leer_referencias
from vmsim.web import comparar, simular

CADENA_TP = "A; B; C; D; A; B; E; A; B; C; D; E"


def test_leer_letras():
    assert leer_referencias("A B Cw") == [Referencia("A"), Referencia("B"), Referencia("C", True)]


def test_las_minusculas_son_la_misma_pagina():
    assert leer_referencias("a, A, bw") == [Referencia("A"), Referencia("A"), Referencia("B", True)]


def test_la_w_sola_es_la_pagina_w():
    # "w" sola es una página; "ww" es la página W escrita
    assert leer_referencias("w ww") == [Referencia("W"), Referencia("W", True)]


def test_punto_y_coma_como_en_el_enunciado():
    assert [r.pagina for r in leer_referencias(CADENA_TP)] == list("ABCDABEABCDE")


def test_los_numeros_siguen_igual():
    assert leer_referencias("7, 0, 1w") == [Referencia(7), Referencia(0), Referencia(1, True)]


@pytest.mark.parametrize("texto, numero", [("A, BC", 2), ("A, 3x", 2), ("Á", 1)])
def test_una_referencia_invalida_se_rechaza(texto, numero):
    with pytest.raises(ValueError, match=f"referencia {numero}"):
        leer_referencias(texto)


@pytest.mark.parametrize("marcos, transferencias", [(3, 9), (4, 10)])
def test_tp5_ej3_fifo_belady(marcos, transferencias):
    # comenzando con la memoria vacía, cada fallo es una transferencia
    assert fifo(leer_referencias(CADENA_TP), marcos).fallos == transferencias


def test_tp5_ej4_lru_con_4_marcos():
    assert lru(leer_referencias(CADENA_TP), 4).fallos == 8


def test_la_web_acepta_letras():
    r = simular({"referencias": CADENA_TP, "marcos": 3, "algoritmo": "FIFO"})
    assert r["fallos"] == 9
    assert r["pasos"][0]["pagina"] == "A"
    assert r["pasos"][6]["victima"] == "D"           # entra E: quedaban D, A, B y D es la que entró primero


def test_comparar_con_letras_muestra_belady():
    r = comparar({"referencias": CADENA_TP, "marcos": 3, "algoritmo": "FIFO"})
    fifo_fila = next(c for c in r["comparacion"] if c["algoritmo"] == "FIFO")
    # curva de 1 a 5 marcos (5 páginas distintas): con 4 marcos hay más fallos que con 3
    assert fifo_fila["curva"] == [12, 12, 9, 10, 5]
