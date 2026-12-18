"""Cálculos de paginación con la memoria física (VM-39): TP 4, ejercicio 12.

Memoria física 2^32 bytes, páginas de 2^10 bytes, espacio lógico de 2^16 páginas
(la dirección lógica tiene 16 + 10 = 26 bits). La tabla de páginas tiene un bit de válida.
"""

import pytest

from vmsim.calculos import calcular_paginacion
from vmsim.web_tablas import traducir_tablas


def test_tp4_ej12():
    c = calcular_paginacion(bits_direccion=26, tamanio_pagina=2 ** 10, memoria_fisica=2 ** 32)
    assert c.bits_direccion == 26                    # a) bits de la dirección lógica
    assert c.tamanio_pagina == 1024                  # b) un frame mide lo mismo que una página
    assert c.marcos == 2 ** 22                       # c) frames de la memoria física
    assert c.bits_marco == 22                        # d) bits del frame en la dirección física
    assert c.bits_fisica == 32
    assert c.entradas_tabla == 2 ** 16               # e) una entrada por página
    assert c.bits_entrada == 23                      # f) el número de frame más el bit de válida
    assert c.tamanio_max_programa == 2 ** 26         # g) 64 M


def test_sin_memoria_fisica_no_hay_datos_de_marcos():
    c = calcular_paginacion(bits_direccion=16, tamanio_pagina=1024)
    assert c.memoria_fisica is None and c.marcos is None and c.bits_marco is None and c.bits_entrada is None
    assert c.entradas_tabla == 64                    # las entradas no dependen de la memoria física


@pytest.mark.parametrize("memoria", [3000, 512, 0])
def test_memoria_fisica_invalida(memoria):
    # tiene que ser potencia de 2 y alcanzar al menos para un marco
    with pytest.raises(ValueError, match="memoria física"):
        calcular_paginacion(bits_direccion=16, tamanio_pagina=1024, memoria_fisica=memoria)


# ---------- Web ----------

DATOS = {"modo": "paginacion", "tamanio_pagina": 1024, "bits_direccion": 26, "paginas": "5, 2, 7, -",
         "direcciones": "2100"}


@pytest.mark.parametrize("memoria", ["2^32", "2 ^ 32", 4294967296, "4294967296"])
def test_web_memoria_fisica_como_potencia_o_numero(memoria):
    c = traducir_tablas({**DATOS, "memoria_fisica": memoria})["calculos"]
    assert (c["marcos"], c["bits_marco"], c["bits_entrada"], c["bits_fisica"]) == (2 ** 22, 22, 23, 32)


def test_web_sin_memoria_fisica():
    c = traducir_tablas(DATOS)["calculos"]
    assert c["memoria_fisica"] is None and c["marcos"] is None


@pytest.mark.parametrize("cambio, fragmento", [
    ({"memoria_fisica": "2^x"}, "memoria física"),
    ({"memoria_fisica": 3000}, "memoria física"),
    ({"memoria_fisica": "2^12", "paginas": "5, 2, 7"}, "marco 5"),   # con 4 marcos no existe el marco 5
])
def test_web_memoria_fisica_invalida(cambio, fragmento):
    r = traducir_tablas({**DATOS, **cambio})
    assert list(r) == ["error"] and fragmento in r["error"]
