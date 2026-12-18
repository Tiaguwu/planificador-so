"""Cálculos de un programa con paginación (VM-36).

Con n bits de dirección lógica y páginas de 2^o: o bits de offset y n − o de página.
Un programa tiene al menos una instrucción, así que ocupa al menos una página.
Los tamaños están en la unidad direccionable de la memoria (palabras o bytes).
Con el tamaño de la memoria física (VM-39) salen además los marcos, los bits de la
dirección física y los de cada entrada de la tabla de páginas (marco + bit de válida).
"""

from dataclasses import dataclass

from vmsim.direcciones import bits_desplazamiento


@dataclass(frozen=True)
class CalculosPaginacion:
    bits_direccion: int
    bits_pagina: int
    bits_offset: int
    min_paginas: int
    max_paginas: int
    tamanio_pagina: int
    tamanio_max_programa: int
    entradas_tabla: int                       # una por página posible
    memoria_fisica: int | None = None
    bits_fisica: int | None = None
    marcos: int | None = None
    bits_marco: int | None = None
    bits_entrada: int | None = None           # número de marco + bit de válida


def calcular_paginacion(bits_direccion, tamanio_pagina, memoria_fisica=None):
    bits_offset = bits_desplazamiento(tamanio_pagina)       # valida que sea potencia de 2
    if not isinstance(bits_direccion, int) or bits_direccion <= bits_offset:
        raise ValueError(f"bits de la dirección lógica: tienen que ser más que los {bits_offset} del desplazamiento")
    bits_pagina = bits_direccion - bits_offset
    fisica = {}
    if memoria_fisica is not None:
        if not isinstance(memoria_fisica, int) or memoria_fisica < tamanio_pagina or memoria_fisica & (memoria_fisica - 1):
            raise ValueError(f"memoria física: tiene que ser una potencia de 2 de al menos {tamanio_pagina} (un marco)")
        bits_fisica = memoria_fisica.bit_length() - 1
        bits_marco = bits_fisica - bits_offset
        fisica = dict(memoria_fisica=memoria_fisica, bits_fisica=bits_fisica, marcos=2 ** bits_marco,
                      bits_marco=bits_marco, bits_entrada=bits_marco + 1)
    return CalculosPaginacion(
        bits_direccion=bits_direccion, bits_pagina=bits_pagina, bits_offset=bits_offset,
        min_paginas=1, max_paginas=2 ** bits_pagina,
        tamanio_pagina=tamanio_pagina, tamanio_max_programa=2 ** bits_direccion,
        entradas_tabla=2 ** bits_pagina, **fisica,
    )


def tasa_aciertos_necesaria(t_tlb, t_mem, objetivo, incluye_dato=True):
    """VM-41: la tasa de aciertos de la TLB que baja el promedio hasta el objetivo.

    Sin el dato (sobrecarga de la traducción): t_TLB + (1 − h) × t_mem.
    Con el dato (TAE de la TLB, VM-19): t_TLB + t_mem + (1 − h) × t_mem.
    Se despeja h; si el objetivo se cumple aun sin aciertos, alcanza con 0.
    """
    if t_tlb < 0:
        raise ValueError("tiempo de la TLB: no puede ser negativo")
    if t_mem <= 0:
        raise ValueError("tiempo de memoria: tiene que ser mayor que 0")
    minimo = t_tlb + (t_mem if incluye_dato else 0)            # acertando siempre
    if objetivo <= minimo:
        raise ValueError(f"objetivo imposible: ni acertando siempre en la TLB se baja de {minimo:g}")
    h = 1 - (objetivo - minimo) / t_mem
    return max(0.0, h)
