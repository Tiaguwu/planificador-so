"""Direcciones lógicas: lectura (decimal, hexa o binario) y traducción a página y desplazamiento (VM-15, VM-20)."""

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Direccion:
    valor: int
    escritura: bool = False


def leer_direcciones(texto):
    """'3500, 0x0DAC, 0b1101w' -> [Direccion(3500), Direccion(3500), Direccion(13, True)]."""
    direcciones = []
    for numero, parte in enumerate(re.split(r"[,\s]+", texto.strip()), start=1):
        coincide = re.fullmatch(r"(0[xX][0-9a-fA-F]+|0[bB][01]+|\d+)([wW]?)", parte)
        if not coincide:
            raise ValueError(f"dirección {numero}: '{parte}' no es una dirección (ej.: 3500, 0x0DAC, 0b1101 o 3500w)")
        valor = int(coincide.group(1), 0)      # base 0: Python reconoce 0x y 0b solo
        direcciones.append(Direccion(valor, bool(coincide.group(2))))
    return direcciones


def _validar_tamanio(tamanio_pagina):
    if tamanio_pagina < 1 or tamanio_pagina & (tamanio_pagina - 1):
        raise ValueError(f"tamaño de página: {tamanio_pagina} no es una potencia de 2 (ej.: 512, 1024, 4096)")


def bits_desplazamiento(tamanio_pagina):
    _validar_tamanio(tamanio_pagina)
    return tamanio_pagina.bit_length() - 1


def traducir(direccion, tamanio_pagina):
    """Dirección lógica -> (número de página, desplazamiento)."""
    _validar_tamanio(tamanio_pagina)
    return divmod(direccion, tamanio_pagina)


def fisica(marco, desplazamiento, tamanio_pagina):
    return marco * tamanio_pagina + desplazamiento