from vmsim.algoritmos import fifo, optimo, reloj, reloj_mejorado
from vmsim.modelo import leer_referencias


def test_reloj_llena_los_marcos_con_r_en_1_y_el_puntero_avanza():
    pasos = reloj(leer_referencias("1, 2, 3"), 3).pasos

    assert [(p.marcos, p.bits_r, p.puntero) for p in pasos] == [
        ((1, None, None), (1, 0, 0), 1),
        ((1, 2, None), (1, 1, 0), 2),
        ((1, 2, 3), (1, 1, 1), 0),
    ]


def test_reloj_con_todos_los_r_en_1_da_la_vuelta_completa():
    ultimo = reloj(leer_referencias("1, 2, 3, 4"), 3).pasos[-1]

    assert ultimo.recorrido == (0, 1, 2, 0)   # pone en 0 los R de 1, 2 y 3 y vuelve al 0
    assert ultimo.victima == 1
    assert ultimo.marcos == (4, 2, 3)
    assert ultimo.bits_r == (1, 0, 0)
    assert ultimo.puntero == 1


def test_reloj_da_segunda_oportunidad_a_la_pagina_referenciada():
    # Después de cargar el 4, el 2 se vuelve a usar (R = 1): al llegar el 5 se salva y sale el 3.
    referencias = leer_referencias("1, 2, 3, 4, 2, 5")

    ultimo = reloj(referencias, 3).pasos[-1]
    assert ultimo.recorrido == (1, 2)
    assert ultimo.victima == 3
    assert fifo(referencias, 3).pasos[-1].victima == 2   # FIFO, en cambio, saca el 2


def test_reloj_un_acierto_pone_r_en_1_y_no_mueve_el_puntero():
    pasos = reloj(leer_referencias("1, 2, 3, 4, 2"), 3).pasos

    assert pasos[-2].bits_r == (1, 0, 0) and pasos[-2].puntero == 1
    assert pasos[-1].bits_r == (1, 1, 0) and pasos[-1].puntero == 1


def test_reloj_mejorado_prefiere_una_pagina_limpia():
    # Todos con R = 1; el 1 está modificado. 1.ª vuelta: no hay (0,0). 2.ª vuelta: no hay (0,1),
    # pero pone los R en 0. Otra 1.ª vuelta: el 2 es (0,0) y sale, aunque el 1 se cargó antes.
    referencias = leer_referencias("1w, 2, 3, 4")

    ultimo = reloj_mejorado(referencias, 3).pasos[-1]
    assert ultimo.recorrido == (0, 1, 2, 0, 1, 2, 0, 1)
    assert ultimo.victima == 2
    assert not ultimo.a_disco
    assert ultimo.puntero == 2
    assert reloj(referencias, 3).pasos[-1].victima == 1   # el reloj común saca el 1 y lo escribe


def test_reloj_mejorado_si_todas_estan_modificadas_saca_una_en_la_cuarta_vuelta():
    ultimo = reloj_mejorado(leer_referencias("1w, 2w, 3w, 4"), 3).pasos[-1]

    assert len(ultimo.recorrido) == 10           # 3 + 3 + 3 + 1
    assert ultimo.victima == 1
    assert ultimo.a_disco


def test_reloj_mejorado_guarda_los_bits_m():
    pasos = reloj_mejorado(leer_referencias("1, 2w, 1w"), 2).pasos

    assert [p.bits_m for p in pasos] == [(0, 0), (0, 1), (1, 1)]


def test_los_relojes_no_tienen_menos_fallos_que_el_optimo():
    for cadena in ["1,2,3,4,1,2,5,1,2,3,4,5", "7,0,1,2,0,3,0,4,2,3,0,3,2,1,2,0,1,7,0,1", "1w,2,3,1,4w,2,5"]:
        referencias = leer_referencias(cadena)
        for marcos in (1, 2, 3, 4):
            minimo = optimo(referencias, marcos).fallos
            assert reloj(referencias, marcos).fallos >= minimo
            assert reloj_mejorado(referencias, marcos).fallos >= minimo


def test_los_otros_algoritmos_no_tienen_bits_ni_puntero():
    paso = fifo(leer_referencias("1"), 1).pasos[0]

    assert paso.bits_r is None and paso.bits_m is None and paso.puntero is None
    assert paso.recorrido == ()