import pytest

from vmsim.accesos import eat_paginacion, simular_accesos
from vmsim.algoritmos import fifo, lru, reloj
from vmsim.direcciones import leer_direcciones

# Páginas de 1024: 3500 y 3600 y 3700 están en la página 3, 100 y 50 en la 0, 2100 en la 2.
DIRECCIONES = leer_direcciones("3500, 3600, 100, 3700, 2100, 50")
DATOS = dict(tamanio_pagina=1024, marcos=2, algoritmo=fifo, entradas_tlb=1, reemplazo_tlb="FIFO",
             t_tlb=20, t_mem=100, t_fallo=1000)


def test_cada_acceso_se_traduce_paso_a_paso():
    resultado = simular_accesos(DIRECCIONES, **DATOS)

    resumen = [(a.pagina, a.desplazamiento, a.acierto_tlb, a.fallo_pagina, a.marco, a.fisica, a.tiempo)
               for a in resultado.accesos]
    assert resumen == [
        (3, 428, False, True, 0, 428, 1220),     # memoria vacía: fallo de TLB y de página
        (3, 528, True, False, 0, 528, 120),      # la traducción ya está en la TLB
        (0, 100, False, True, 1, 1124, 1220),
        (3, 628, False, False, 0, 628, 220),     # la TLB (1 entrada) tiene la 0: va a la tabla
        (2, 52, False, True, 0, 52, 1220),       # FIFO saca la 3 del marco 0
        (0, 50, False, False, 1, 1074, 220),
    ]


def test_la_tlb_saca_entradas_cuando_se_llena():
    accesos = simular_accesos(DIRECCIONES, **DATOS).accesos

    assert [a.sale_tlb for a in accesos] == [None, None, 3, 0, None, 2]
    assert accesos[2].tlb == ((0, 1),)


def test_si_una_pagina_sale_de_memoria_se_invalida_en_la_tlb():
    # En el acceso 5 la página 3 sale del marco 0 y entra la 2 en su lugar. Si la TLB siguiera
    # diciendo "3 -> marco 0", un pedido a la página 3 leería los datos de la 2.
    acceso = simular_accesos(DIRECCIONES, **DATOS).accesos[4]

    assert acceso.victima == 3
    assert acceso.invalidada is True
    assert acceso.sale_tlb is None               # el lugar quedó libre al invalidar
    assert acceso.tlb == ((2, 0),)


def test_indicadores_y_tae():
    resultado = simular_accesos(DIRECCIONES, **DATOS)

    assert resultado.aciertos_tlb == 1
    assert resultado.fallos_pagina == 3
    assert resultado.tasa_aciertos == pytest.approx(1 / 6)
    assert resultado.tae_simulado == pytest.approx(4220 / 6)              # promedio de los tiempos
    assert resultado.tae_formula == pytest.approx(1 / 6 * 120 + 5 / 6 * 220)   # sin fallos de página


def test_funciona_con_cualquier_algoritmo_de_la_etapa_1_y_tlb_lru():
    direcciones = leer_direcciones("0, 1024, 0, 2048, 0, 3072")       # páginas 0, 1, 0, 2, 0, 3
    datos = {**DATOS, "entradas_tlb": 2, "reemplazo_tlb": "LRU"}

    # Con LRU en memoria, la página 0 (la más usada) nunca sale: la TLB acierta cada vez que vuelve
    con_lru = simular_accesos(direcciones, **{**datos, "algoritmo": lru}).accesos
    assert [a.acierto_tlb for a in con_lru] == [False, False, True, False, True, False]

    # Con el Reloj, al llegar la 2 todas tienen R = 1: da la vuelta y saca la 0, que se invalida en la TLB
    con_reloj = simular_accesos(direcciones, **{**datos, "algoritmo": reloj}).accesos
    assert (con_reloj[3].victima, con_reloj[3].invalidada) == (0, True)
    assert con_reloj[4].fallo_pagina and not con_reloj[4].acierto_tlb


def test_las_escrituras_llegan_al_algoritmo():
    resultado = simular_accesos(leer_direcciones("0w, 1024, 2048"), **{**DATOS, "marcos": 1})

    assert resultado.accesos[1].a_disco is True     # la página 0 estaba escrita


@pytest.mark.parametrize("cambio, campo", [
    ({"t_tlb": -1}, "tiempo de TLB"), ({"t_mem": -5}, "tiempo de memoria"), ({"t_fallo": -1}, "tiempo de fallo"),
])
def test_tiempos_negativos(cambio, campo):
    with pytest.raises(ValueError, match=campo):
        simular_accesos(DIRECCIONES, **{**DATOS, **cambio})


def test_eat_de_la_clase_con_el_ejemplo_de_la_diapositiva_42():
    # memoria 200 ns, servir un fallo 8 ms, un fallo cada 1000 accesos
    assert eat_paginacion(0.001, t_mem=200, t_servicio=8_000_000) == pytest.approx(8199.8)
    assert eat_paginacion(0, t_mem=200, t_servicio=8_000_000) == 200


def test_tae_de_la_clase_con_la_tasa_de_fallos_observada():
    resultado = simular_accesos(DIRECCIONES, **DATOS)

    assert resultado.tasa_fallos_pagina == pytest.approx(3 / 6)
    assert resultado.tae_clase == pytest.approx(0.5 * 100 + 0.5 * 1000)
