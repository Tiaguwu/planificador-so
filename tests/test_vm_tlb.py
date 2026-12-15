import pytest

from vmsim.tlb import TLB


def test_una_tlb_vacia_no_encuentra_nada():
    tlb = TLB(2, "FIFO")

    assert tlb.buscar(1) is None
    assert tlb.entradas == (None, None)


def test_agregar_y_buscar_una_traduccion():
    tlb = TLB(2, "FIFO")

    assert tlb.agregar(1, 5) is None            # había lugar: no sale nadie
    assert tlb.buscar(1) == 5
    assert tlb.entradas == ((1, 5), None)


def test_llena_con_fifo_sale_la_primera_que_entro():
    tlb = TLB(2, "FIFO")
    tlb.agregar(1, 5)
    tlb.agregar(2, 7)
    tlb.buscar(1)                               # usarla no la salva

    assert tlb.agregar(3, 9) == 1
    assert tlb.entradas == ((3, 9), (2, 7))     # la nueva ocupa el lugar de la que salió


def test_llena_con_lru_sale_la_usada_hace_mas_tiempo():
    tlb = TLB(2, "LRU")
    tlb.agregar(1, 5)
    tlb.agregar(2, 7)
    tlb.buscar(1)                               # ahora la 2 es la menos usada

    assert tlb.agregar(3, 9) == 2
    assert tlb.entradas == ((1, 5), (3, 9))


def test_invalidar_libera_la_entrada():
    tlb = TLB(2, "FIFO")
    tlb.agregar(1, 5)
    tlb.agregar(2, 7)

    assert tlb.invalidar(1) is True
    assert tlb.buscar(1) is None
    assert tlb.agregar(3, 9) is None            # usa el lugar libre: no sale nadie
    assert tlb.entradas == ((3, 9), (2, 7))


def test_invalidar_una_pagina_que_no_esta():
    assert TLB(2, "LRU").invalidar(4) is False


@pytest.mark.parametrize("capacidad, politica, campo", [(0, "FIFO", "TLB"), (2, "OPTIMO", "reemplazo de la TLB")])
def test_datos_invalidos(capacidad, politica, campo):
    with pytest.raises(ValueError, match=campo):
        TLB(capacidad, politica)