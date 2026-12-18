"""Cálculos de un programa con paginación (VM-36).

Con n bits de dirección lógica y páginas de 2^o: o bits de offset y n − o de página.
Un programa tiene al menos una instrucción, así que ocupa al menos una página.
Los tamaños están en la unidad direccionable de la memoria (palabras o bytes).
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


def calcular_paginacion(bits_direccion, tamanio_pagina):
    bits_offset = bits_desplazamiento(tamanio_pagina)       # valida que sea potencia de 2
    if not isinstance(bits_direccion, int) or bits_direccion <= bits_offset:
        raise ValueError(f"bits de la dirección lógica: tienen que ser más que los {bits_offset} del desplazamiento")
    bits_pagina = bits_direccion - bits_offset
    return CalculosPaginacion(
        bits_direccion=bits_direccion, bits_pagina=bits_pagina, bits_offset=bits_offset,
        min_paginas=1, max_paginas=2 ** bits_pagina,
        tamanio_pagina=tamanio_pagina, tamanio_max_programa=2 ** bits_direccion,
    )
