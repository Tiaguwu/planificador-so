import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Referencia:
    pagina: int
    escritura: bool = False


def leer_referencias(texto):
    """'7, 0, 1w' -> [Referencia(7), Referencia(0), Referencia(1, True)] (VM-3).
    Las páginas también pueden ser una letra (VM-38): 'A B Cw'; las minúsculas son la misma página."""
    referencias = []
    for numero, parte in enumerate(re.split(r"[,;\s]+", texto.strip()), start=1):
        coincide = re.fullmatch(r"(\d+|[A-Za-z])([wW]?)", parte)
        if not coincide:
            raise ValueError(f"referencia {numero}: '{parte}' no es una página (ej.: 3, 3w, A o Aw)")
        pagina = coincide.group(1)
        pagina = int(pagina) if pagina.isdigit() else pagina.upper()
        referencias.append(Referencia(pagina, bool(coincide.group(2))))
    return referencias


@dataclass(frozen=True)
class Paso:
    referencia: Referencia
    marcos: tuple          # página en cada marco, None si está vacío
    fallo: bool
    victima: int | None = None
    a_disco: bool = False  # la víctima estaba modificada
    # Solo en los relojes (en los demás quedan en None / vacío):
    bits_r: tuple | None = None   # bit R de cada marco (0 si está vacío)
    bits_m: tuple | None = None   # bit M de cada marco
    puntero: int | None = None    # marco al que apunta el puntero después del paso
    recorrido: tuple = ()         # marcos que miró el puntero para elegir la víctima


@dataclass(frozen=True)
class Resultado:
    pasos: tuple

    @property
    def fallos(self):
        return sum(p.fallo for p in self.pasos)

    @property
    def reemplazos(self):
        return sum(p.victima is not None for p in self.pasos)

    @property
    def escrituras(self):
        return sum(p.a_disco for p in self.pasos)

    @property
    def tasa(self):
        return self.fallos / len(self.pasos)