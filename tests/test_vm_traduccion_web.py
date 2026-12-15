import json

import pytest

from simuladores.servidor import crear_app
from vmsim.ejemplos import EJEMPLOS_TRADUCCION
from vmsim.web import ejemplos_traduccion, traducir_accesos

DATOS = {"direcciones": "3500, 3600, 100, 3700, 2100, 50", "tamanio_pagina": 1024, "marcos": 2,
         "algoritmo": "FIFO", "entradas_tlb": 1, "reemplazo_tlb": "FIFO", "t_tlb": 20, "t_mem": 100, "t_fallo": 1000}


def test_traducir_accesos_y_es_json():
    resultado = traducir_accesos(DATOS)

    json.dumps(resultado)
    assert resultado["bits_desplazamiento"] == 10
    assert resultado["aciertos_tlb"] == 1 and resultado["fallos_pagina"] == 3
    assert resultado["tae_simulado"] == pytest.approx(4220 / 6)
    assert resultado["accesos"][4] == {
        "direccion": 2100, "escritura": False, "pagina": 2, "desplazamiento": 52,
        "acierto_tlb": False, "fallo_pagina": True, "marco": 0, "fisica": 52, "tiempo": 1220,
        "victima": 3, "a_disco": False, "invalidada": True, "sale_tlb": None,
        "tlb": [[2, 0]], "marcos": [2, 0],
    }


def test_acepta_hexa_tiempos_con_coma_y_sin_tiempo_de_fallo():
    datos = {**DATOS, "direcciones": "0x0DAC, 0xE10", "reemplazo_tlb": "lru", "t_tlb": "20,5"}
    del datos["t_fallo"]

    resultado = traducir_accesos(datos)
    assert [a["pagina"] for a in resultado["accesos"]] == [3, 3]
    assert resultado["t_tlb"] == 20.5 and resultado["t_fallo"] == 0


@pytest.mark.parametrize("cambio, campo", [
    ({"direcciones": ""}, "direcciones"),
    ({"direcciones": "1, zz"}, "dirección 2"),
    ({"tamanio_pagina": 1000}, "tamaño de página"),
    ({"tamanio_pagina": "mil"}, "tamaño de página"),
    ({"marcos": 0}, "marcos"),
    ({"algoritmo": "NRU"}, "algoritmo"),
    ({"entradas_tlb": 0}, "entradas de la TLB"),
    ({"entradas_tlb": 17}, "entradas de la TLB"),
    ({"reemplazo_tlb": "RELOJ"}, "reemplazo de la TLB"),
    ({"t_tlb": "x"}, "tiempo de TLB"),
    ({"t_mem": -1}, "tiempo de memoria"),
    ({"t_mem": ""}, "tiempo de memoria"),
])
def test_datos_invalidos_nombran_el_campo(cambio, campo):
    assert campo in traducir_accesos({**DATOS, **cambio})["error"]


def test_ejemplos_de_traduccion():
    for ejemplo in EJEMPLOS_TRADUCCION:
        resultado = traducir_accesos(ejemplo["datos"])
        assert "error" not in resultado
        assert ejemplo["conclusion"]
        if "tasa_minima" in ejemplo:
            assert resultado["tasa_aciertos"] >= ejemplo["tasa_minima"]
        if "tasa_maxima" in ejemplo:
            assert resultado["tasa_aciertos"] <= ejemplo["tasa_maxima"]
        if "invalida_en" in ejemplo:
            assert resultado["accesos"][ejemplo["invalida_en"] - 1]["invalidada"]


def test_el_ciclo_acierta_todo_con_una_tlb_de_3():
    datos = {**EJEMPLOS_TRADUCCION[1]["datos"], "entradas_tlb": 3}

    assert traducir_accesos(datos)["aciertos_tlb"] == 6


def test_servidor_traducir_y_ejemplos():
    cliente = crear_app().test_client()

    ok = cliente.post("/memoria-virtual/api/traducir", json=DATOS)
    assert ok.status_code == 200 and ok.get_json()["aciertos_tlb"] == 1
    mal = cliente.post("/memoria-virtual/api/traducir", json={**DATOS, "tamanio_pagina": 1000})
    assert mal.status_code == 400 and "tamaño de página" in mal.get_json()["error"]
    assert len(cliente.get("/memoria-virtual/api/ejemplos-traduccion").get_json()) == len(ejemplos_traduccion())


def test_traducir_devuelve_el_tae_de_la_clase():
    resultado = traducir_accesos(DATOS)

    assert resultado["tasa_fallos_pagina"] == pytest.approx(0.5)
    assert resultado["tae_clase"] == pytest.approx(550)
