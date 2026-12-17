"""Segmentación paginada como en la práctica (VM-33).

La dirección lógica se parte por anchos de bits: segmento | página | offset.
Las tablas están en memoria: la entrada del segmento s está en
base_segmentos + s × tamaño de entrada y guarda dónde empieza la tabla de páginas
de ese segmento; la entrada de la página p está en base_paginas + p × tamaño de entrada
y guarda el marco. La física es el marco yuxtapuesto con el offset.
Todas las direcciones y tamaños están en la unidad direccionable (palabras o bytes).
"""

from dataclasses import dataclass, field

from vmsim.tablas import Motivo


@dataclass(frozen=True)
class Calculos:
    min_segmentos: int
    max_segmentos: int
    min_paginas: int
    max_paginas: int
    paginas_por_segmento: int
    tamanio_pagina: int
    tamanio_max_segmento: int
    tamanio_max_programa: int


@dataclass(frozen=True)
class Formato:
    bits_segmento: int
    bits_pagina: int
    bits_offset: int

    def __post_init__(self):
        for nombre in ("bits_segmento", "bits_pagina", "bits_offset"):
            valor = getattr(self, nombre)
            if not isinstance(valor, int) or valor < 1:
                raise ValueError(f"{nombre.replace('_', ' de ')}: tiene que ser al menos 1")

    @property
    def bits_total(self):
        return self.bits_segmento + self.bits_pagina + self.bits_offset

    def partir(self, direccion):
        """(segmento, página, offset) leyendo los bits de izquierda a derecha."""
        if not 0 <= direccion < 2 ** self.bits_total:
            raise ValueError(f"dirección: {direccion} no entra en {self.bits_total} bits")
        offset = direccion % 2 ** self.bits_offset
        pagina = (direccion >> self.bits_offset) % 2 ** self.bits_pagina
        segmento = direccion >> (self.bits_offset + self.bits_pagina)
        return segmento, pagina, offset

    @property
    def calculos(self):
        """Puntos a, b, c y d de la práctica (un programa tiene al menos una instrucción)."""
        return Calculos(
            min_segmentos=1, max_segmentos=2 ** self.bits_segmento,
            min_paginas=1, max_paginas=2 ** (self.bits_segmento + self.bits_pagina),
            paginas_por_segmento=2 ** self.bits_pagina,
            tamanio_pagina=2 ** self.bits_offset,
            tamanio_max_segmento=2 ** (self.bits_pagina + self.bits_offset),
            tamanio_max_programa=2 ** self.bits_total,
        )


@dataclass(frozen=True)
class Segmento:
    base_paginas: int                       # dónde empieza su tabla de páginas
    marcos: dict = field(default_factory=dict)   # página -> marco (None o ausente = no cargada)


@dataclass(frozen=True)
class Tablas:
    base_segmentos: int
    entrada_segmento: int
    entrada_pagina: int
    segmentos: dict                         # segmento -> Segmento

    def __post_init__(self):
        if self.base_segmentos < 0:
            raise ValueError("dirección de la tabla de segmentos: no puede ser negativa")
        if self.entrada_segmento < 1:
            raise ValueError("tamaño de una entrada de la tabla de segmentos: tiene que ser al menos 1")
        if self.entrada_pagina < 1:
            raise ValueError("tamaño de una entrada de la tabla de páginas: tiene que ser al menos 1")


@dataclass(frozen=True)
class Recorrido:
    segmento: int
    pagina: int
    offset: int
    entrada_segmento: int                   # dirección de la entrada del segmento
    base_paginas: int | None = None
    entrada_pagina: int | None = None       # dirección de la entrada de la página
    marco: int | None = None
    fisica: int | None = None
    error: Motivo | None = None

    @property
    def valida(self):
        return self.error is None


def traducir_segpag(direccion, formato, tablas):
    segmento, pagina, offset = formato.partir(direccion)
    datos = dict(segmento=segmento, pagina=pagina, offset=offset,
                 entrada_segmento=tablas.base_segmentos + segmento * tablas.entrada_segmento)
    if segmento not in tablas.segmentos:
        return Recorrido(**datos, error=Motivo.SEGMENTO_INEXISTENTE)
    seg = tablas.segmentos[segmento]
    datos.update(base_paginas=seg.base_paginas,
                 entrada_pagina=seg.base_paginas + pagina * tablas.entrada_pagina)
    marco = seg.marcos.get(pagina)
    if marco is None:
        return Recorrido(**datos, error=Motivo.PAGINA_NO_PRESENTE)
    return Recorrido(**datos, marco=marco, fisica=(marco << formato.bits_offset) | offset)
