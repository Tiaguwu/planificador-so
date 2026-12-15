"""Simulación de accesos a memoria: traducción, TLB y fallos de página (VM-16 a VM-19, VM-23)."""

from dataclasses import dataclass

from vmsim.direcciones import fisica, traducir
from vmsim.modelo import Referencia
from vmsim.tlb import TLB


@dataclass(frozen=True)
class Acceso:
    direccion: int
    escritura: bool
    pagina: int
    desplazamiento: int
    acierto_tlb: bool
    fallo_pagina: bool
    marco: int
    fisica: int
    tiempo: float
    victima: int | None       # página que salió de memoria (fallo con reemplazo)
    a_disco: bool             # la víctima estaba modificada
    invalidada: bool          # la víctima estaba en la TLB y se borró
    sale_tlb: int | None      # página que salió de la TLB para hacer lugar
    tlb: tuple                # foto de la TLB después del acceso
    marcos: tuple             # foto de los marcos después del acceso


def eat_paginacion(p, *, t_mem, t_servicio):
    """TAE de la teoría (clase 4.2, diapositiva 41): (1 − p)·t_mem + p·t_servicio, con p = tasa de fallos de página."""
    return (1 - p) * t_mem + p * t_servicio


@dataclass(frozen=True)
class ResultadoAccesos:
    accesos: tuple
    t_tlb: float
    t_mem: float
    t_fallo: float = 0

    @property
    def aciertos_tlb(self):
        return sum(a.acierto_tlb for a in self.accesos)

    @property
    def fallos_pagina(self):
        return sum(a.fallo_pagina for a in self.accesos)

    @property
    def tasa_aciertos(self):
        return self.aciertos_tlb / len(self.accesos)

    @property
    def tasa_fallos_pagina(self):
        return self.fallos_pagina / len(self.accesos)

    @property
    def tae_clase(self):
        return eat_paginacion(self.tasa_fallos_pagina, t_mem=self.t_mem, t_servicio=self.t_fallo)

    @property
    def tae_simulado(self):
        return sum(a.tiempo for a in self.accesos) / len(self.accesos)

    @property
    def tae_formula(self):
        h = self.tasa_aciertos
        return h * (self.t_tlb + self.t_mem) + (1 - h) * (self.t_tlb + 2 * self.t_mem)


def _validar_tiempos(t_tlb, t_mem, t_fallo):
    for valor, nombre in ((t_tlb, "tiempo de TLB"), (t_mem, "tiempo de memoria"), (t_fallo, "tiempo de fallo")):
        if valor < 0:
            raise ValueError(f"{nombre}: no puede ser negativo")


def simular_accesos(direcciones, *, tamanio_pagina, marcos, algoritmo, entradas_tlb, reemplazo_tlb,
                    t_tlb, t_mem, t_fallo=0):
    _validar_tiempos(t_tlb, t_mem, t_fallo)
    traducidas = [traducir(d.valor, tamanio_pagina) for d in direcciones]

    # 1. Las páginas forman una cadena de referencias: el algoritmo de la etapa 1 decide los fallos (VM-16)
    referencias = [Referencia(pagina, d.escritura) for d, (pagina, _) in zip(direcciones, traducidas)]
    pasos = algoritmo(referencias, marcos).pasos

    # 2. Encima, la TLB, de a un acceso
    tlb = TLB(entradas_tlb, reemplazo_tlb)
    accesos = []
    for d, (pagina, desplazamiento), paso in zip(direcciones, traducidas, pasos):
        marco = paso.marcos.index(pagina)
        invalidada = False
        sale_tlb = None
        if tlb.buscar(pagina) is not None:
            acierto, tiempo = True, t_tlb + t_mem
        else:
            acierto = False
            tiempo = t_tlb + 2 * t_mem               # TLB, tabla de páginas y dato (VM-18)
            if paso.fallo:
                tiempo += t_fallo
            if paso.victima is not None:             # la víctima ya no está en memoria (VM-17)
                invalidada = tlb.invalidar(paso.victima)
            sale_tlb = tlb.agregar(pagina, marco)
        accesos.append(Acceso(
            d.valor, d.escritura, pagina, desplazamiento, acierto, paso.fallo, marco,
            fisica(marco, desplazamiento, tamanio_pagina), tiempo, paso.victima, paso.a_disco,
            invalidada, sale_tlb, tlb.entradas, paso.marcos))

    return ResultadoAccesos(tuple(accesos), t_tlb, t_mem, t_fallo)
