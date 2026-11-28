from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Particion:
    id: int
    inicio: int
    tamanio: int
    trabajo: str | None = None

    @property
    def libre(self):
        return self.trabajo is None


class TablaParticiones:
    def __init__(self, tamanio):
        if isinstance(tamanio, bool) or not isinstance(tamanio, int) or tamanio < 1:
            raise ValueError("el tamaño de la memoria debe ser un entero mayor o igual que 1")
        self._particiones = [Particion(1, 0, tamanio)]
        self._proximo_id = 2

    @property
    def particiones(self):
        return tuple(self._particiones)

    def asignar(self, id_particion, trabajo, tamanio):
        i = self._indice_de(id_particion)
        hueco = self._particiones[i]
        if not hueco.libre:
            raise ValueError(f"la partición {id_particion} está ocupada")
        if tamanio < 1 or tamanio > hueco.tamanio:
            raise ValueError(
                f"el trabajo {trabajo} necesita {tamanio} y la partición {id_particion} tiene {hueco.tamanio}"
            )
        nuevas = [replace(hueco, tamanio=tamanio, trabajo=trabajo)]
        sobrante = hueco.tamanio - tamanio
        if sobrante > 0:
            nuevas.append(Particion(self._proximo_id, hueco.inicio + tamanio, sobrante))
            self._proximo_id += 1
        self._particiones[i:i + 1] = nuevas

    def liberar(self, trabajo):
        i = next((i for i, p in enumerate(self._particiones) if p.trabajo == trabajo), None)
        if i is None:
            raise ValueError(f"el trabajo {trabajo} no tiene partición asignada")
        self._particiones[i] = replace(self._particiones[i], trabajo=None)
        if i + 1 < len(self._particiones) and self._particiones[i + 1].libre:
            self._unir(i)
        if i > 0 and self._particiones[i - 1].libre:
            self._unir(i - 1)

    def _unir(self, i):
        izquierda, derecha = self._particiones[i], self._particiones[i + 1]
        self._particiones[i:i + 2] = [
            replace(izquierda, tamanio=izquierda.tamanio + derecha.tamanio)
        ]

    def _indice_de(self, id_particion):
        for i, p in enumerate(self._particiones):
            if p.id == id_particion:
                return i
        raise ValueError(f"no existe la partición {id_particion}")