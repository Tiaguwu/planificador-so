from dataclasses import dataclass


@dataclass(frozen=True)
class Trabajo:
    nombre: str
    arribo: int
    duracion: int
    memoria: int

    def __post_init__(self):
        if not isinstance(self.nombre, str) or self.nombre.strip() == "":
            raise ValueError("nombre debe ser un texto no vacío")
        _validar_entero("arribo", self.arribo, 0)
        _validar_entero("duracion", self.duracion, 1)
        _validar_entero("memoria", self.memoria, 1)


def _validar_entero(campo, valor, minimo):
    if isinstance(valor, bool) or not isinstance(valor, int) or valor < minimo:
        raise ValueError(f"{campo} debe ser un entero mayor o igual que {minimo}")