"""Traducción con tablas dadas (VM-29): paginación, segmentación y segmentación paginada.

Paginación: los marcos empiezan en múltiplos del tamaño de página, así que
marco * tamaño + desplazamiento es pegar los bits (yuxtaponer).
Segmentación: la base puede ser cualquier número, así que hay que sumar,
después de controlar que el desplazamiento sea menor que el límite.
"""

from dataclasses import dataclass
from enum import Enum

from vmsim.direcciones import fisica, traducir


class Motivo(Enum):
    SEGMENTO_INEXISTENTE = "el segmento no está en la tabla"
    FUERA_DE_LIMITE = "el desplazamiento no es menor que el límite (error de direccionamiento)"
    PAGINA_NO_PRESENTE = "la página no está en memoria (fallo de página)"


@dataclass(frozen=True)
class Traduccion:
    fisica: int | None = None
    error: Motivo | None = None
    segmento: int | None = None
    base: int | None = None
    limite: int | None = None
    pagina: int | None = None
    desplazamiento: int | None = None
    marco: int | None = None

    @property
    def valida(self):
        return self.error is None


def _por_tabla_de_paginas(desplazamiento_total, tamanio_pagina, tabla, **ya_sabido):
    """Parte en página y desplazamiento, busca el marco y yuxtapone."""
    pagina, desplazamiento = traducir(desplazamiento_total, tamanio_pagina)
    marco = tabla.get(pagina)
    if marco is None:
        return Traduccion(error=Motivo.PAGINA_NO_PRESENTE, pagina=pagina,
                          desplazamiento=desplazamiento, **ya_sabido)
    return Traduccion(fisica=fisica(marco, desplazamiento, tamanio_pagina), pagina=pagina,
                      desplazamiento=desplazamiento, marco=marco, **ya_sabido)


def traducir_paginacion(direccion, tamanio_pagina, tabla):
    """tabla: página -> marco (None = no presente)."""
    return _por_tabla_de_paginas(direccion, tamanio_pagina, tabla)


def traducir_segmentacion(segmento, desplazamiento, tabla):
    """tabla: segmento -> (base, límite)."""
    if segmento not in tabla:
        return Traduccion(error=Motivo.SEGMENTO_INEXISTENTE, segmento=segmento,
                          desplazamiento=desplazamiento)
    base, limite = tabla[segmento]
    datos = dict(segmento=segmento, base=base, limite=limite, desplazamiento=desplazamiento)
    if desplazamiento >= limite:
        return Traduccion(error=Motivo.FUERA_DE_LIMITE, **datos)
    return Traduccion(fisica=base + desplazamiento, **datos)


def traducir_segmentada_paginada(segmento, desplazamiento, tamanio_pagina, tabla):
    """tabla: segmento -> (límite en bytes, tabla de páginas del segmento)."""
    if segmento not in tabla:
        return Traduccion(error=Motivo.SEGMENTO_INEXISTENTE, segmento=segmento,
                          desplazamiento=desplazamiento)
    limite, paginas = tabla[segmento]
    if desplazamiento >= limite:
        return Traduccion(error=Motivo.FUERA_DE_LIMITE, segmento=segmento, limite=limite,
                          desplazamiento=desplazamiento)
    return _por_tabla_de_paginas(desplazamiento, tamanio_pagina, paginas,
                                 segmento=segmento, limite=limite)
