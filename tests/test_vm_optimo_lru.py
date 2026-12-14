from vmsim.algoritmos import fifo, lru, optimo
from vmsim.modelo import leer_referencias

SILBERSCHATZ = leer_referencias("7,0,1,2,0,3,0,4,2,3,0,3,2,1,2,0,1,7,0,1")


def fotos(resultado, hasta):
    return [(p.marcos, p.victima) for p in resultado.pasos[:hasta]]


def test_optimo_silberschatz_con_3_marcos():
    resultado = optimo(SILBERSCHATZ, 3)

    assert resultado.fallos == 9
    assert resultado.reemplazos == 6


def test_optimo_saca_la_que_se_usa_mas_tarde():
    # En la referencia 4 (índice 7) están 2, 0 y 3: el 2 se usa en 8, el 3 en 9 y el 0 en 10
    assert fotos(optimo(SILBERSCHATZ, 3), 8)[3:] == [
        ((2, 0, 1), 7),      # 7 recién vuelve al final
        ((2, 0, 1), None),
        ((2, 0, 3), 1),      # 1 se usa en 13, más tarde que 2 (8) y 0 (6)
        ((2, 0, 3), None),
        ((2, 4, 3), 0),
    ]


def test_optimo_si_ninguna_se_vuelve_a_usar_sale_la_primera_que_se_cargo():
    assert optimo(leer_referencias("1, 2, 3, 2, 4"), 3).pasos[-1].victima == 1


def test_lru_silberschatz_con_3_marcos():
    resultado = lru(SILBERSCHATZ, 3)

    assert resultado.fallos == 12
    assert resultado.reemplazos == 9


def test_lru_saca_la_que_se_uso_hace_mas_tiempo():
    # En el índice 7 (página 4): 2 se usó en 3, 3 en 5 y 0 en 6 -> sale 2
    assert fotos(lru(SILBERSCHATZ, 3), 8)[5:] == [
        ((2, 0, 3), 1),
        ((2, 0, 3), None),
        ((4, 0, 3), 2),
    ]


def test_ninguno_tiene_menos_fallos_que_el_optimo():
    for cadena in ["1,2,3,4,1,2,5,1,2,3,4,5", "7,0,1,2,0,3,0,4,2,3,0,3,2,1,2,0,1,7,0,1", "1,1,2,2,3,1,4"]:
        referencias = leer_referencias(cadena)
        for marcos in (1, 2, 3, 4):
            minimo = optimo(referencias, marcos).fallos
            assert fifo(referencias, marcos).fallos >= minimo
            assert lru(referencias, marcos).fallos >= minimo


def test_las_escrituras_tambien_se_cuentan_en_optimo_y_lru():
    for algoritmo in (optimo, lru):
        assert algoritmo(leer_referencias("1w, 2, 3"), 1).escrituras == 1