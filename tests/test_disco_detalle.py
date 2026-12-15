from discosim.web import simular

PARCIAL = {
    "pistas": "100, 1000, 1050, 200, 2000, 550, 500, 220, 220, 700, 1000",
    "algoritmo": "SSTF", "stm": 20, "vr": 10000, "tt1s": 6 / 64, "tb": 2,
    "tp": 2000, "pc": 320, "sc": "C", "n": 5, "k": 6,
}

CHICO = {**PARCIAL, "pistas": "50, 300", "pc": 100, "tp": 400, "algoritmo": "CSCAN"}


def test_cada_paso_dice_que_peticiones_quedaban_pendientes():
    pasos = simular(PARCIAL)["pasos"]

    assert pasos[0]["numero"] == 8
    assert pasos[0]["pendientes"] == list(range(1, 12))
    assert pasos[1]["pendientes"] == [1, 2, 3, 4, 5, 6, 7, 9, 10, 11]
    assert pasos[-1]["pendientes"] == [pasos[-1]["numero"]]


def test_ir_al_extremo_no_atiende_a_nadie():
    pasos = simular(CHICO)["pasos"]

    assert [p["tipo"] for p in pasos] == ["ATENCION", "EXTREMO", "RETORNO", "ATENCION"]
    assert [p["pendientes"] for p in pasos] == [[1, 2], [1], [1], [1]]


def test_el_sentido_es_el_que_traia_el_brazo_antes_de_moverse():
    pasos = simular(PARCIAL)["pasos"]

    assert pasos[0]["sentido"] == "CRECIENTE"     # empieza subiendo aunque vaya a bajar a 220
    assert pasos[1]["sentido"] == "DECRECIENTE"   # ya bajó de 320 a 220


def test_el_retorno_de_cscan_no_cambia_el_sentido():
    pasos = simular(CHICO)["pasos"]

    assert [p["sentido"] for p in pasos] == ["CRECIENTE"] * 4


def test_fifo_no_usa_sentido():
    pasos = simular({**PARCIAL, "algoritmo": "FIFO"})["pasos"]

    assert all(p["sentido"] is None for p in pasos)
