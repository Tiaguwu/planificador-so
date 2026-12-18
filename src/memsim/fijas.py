"""Particiones fijas (ME-30): TP 4, ejercicio 7.

Las particiones vienen dadas y no cambian: asignar no parte la partición y liberar no la une.
Lo que el trabajo no usa de su partición es fragmentación interna. El motor es el de las
particiones dinámicas con otra tabla; además acumula la interna (ME-31) durante todo el
tiempo que cada trabajo ocupa su partición, no solo en la ventana de la externa (ME-11).
"""

from dataclasses import replace

from memsim.motor import Motor
from memsim.particiones import Particion


class TablaFija:
    def __init__(self, particiones):
        """particiones: lista de (tamaño, inicio); sin inicio (None), seguida de la anterior desde 0."""
        if not particiones:
            raise ValueError("particiones: hace falta al menos una partición")
        armadas, siguiente = [], 0
        for numero, (tamanio, inicio) in enumerate(particiones, start=1):
            if isinstance(tamanio, bool) or not isinstance(tamanio, int) or tamanio < 1:
                raise ValueError(f"partición {numero}: el tamaño tiene que ser un entero mayor que 0")
            inicio = siguiente if inicio is None else inicio
            if isinstance(inicio, bool) or not isinstance(inicio, int) or inicio < 0:
                raise ValueError(f"partición {numero}: la dirección de comienzo tiene que ser un entero ≥ 0")
            armadas.append(Particion(numero, inicio, tamanio))
            siguiente = inicio + tamanio
        armadas.sort(key=lambda p: p.inicio)
        for a, b in zip(armadas, armadas[1:]):
            if a.inicio + a.tamanio > b.inicio:
                raise ValueError(f"particiones: la {a.id} y la {b.id} se superponen")
        self._particiones = armadas
        self._ocupado = {}              # id de partición -> memoria del trabajo que la ocupa

    @property
    def particiones(self):
        return tuple(self._particiones)

    @property
    def mas_grande(self):
        return max(p.tamanio for p in self._particiones)

    @property
    def fin(self):
        return max(p.inicio + p.tamanio for p in self._particiones)

    def asignar(self, id_particion, trabajo, tamanio):
        i = self._indice_de(id_particion)
        particion = self._particiones[i]
        if not particion.libre:
            raise ValueError(f"la partición {id_particion} está ocupada")
        if tamanio < 1 or tamanio > particion.tamanio:
            raise ValueError(f"el trabajo {trabajo} necesita {tamanio} y la partición {id_particion} tiene {particion.tamanio}")
        self._particiones[i] = replace(particion, trabajo=trabajo)
        self._ocupado[id_particion] = tamanio

    def liberar(self, trabajo):
        i = next((i for i, p in enumerate(self._particiones) if p.trabajo == trabajo), None)
        if i is None:
            raise ValueError(f"el trabajo {trabajo} no tiene partición asignada")
        self._ocupado.pop(self._particiones[i].id)
        self._particiones[i] = replace(self._particiones[i], trabajo=None)

    def libre(self):
        """Memoria no asignada: las particiones libres enteras (fragmentación externa)."""
        return sum(p.tamanio for p in self._particiones if p.libre)

    def interna(self):
        """Memoria asignada y no ocupada (fragmentación interna)."""
        return sum(p.tamanio - self._ocupado[p.id] for p in self._particiones if not p.libre)

    def _indice_de(self, id_particion):
        for i, p in enumerate(self._particiones):
            if p.id == id_particion:
                return i
        raise ValueError(f"no existe la partición {id_particion}")


class MotorFijo(Motor):
    def __init__(self, trabajos, estrategia, particiones, *, seleccion, carga, liberacion):
        tabla = TablaFija(particiones)
        for t in trabajos:
            if t.memoria > tabla.mas_grande:
                raise ValueError(f"el trabajo {t.nombre} pide {t.memoria} y la partición más grande es de {tabla.mas_grande}")
        # El motor de las dinámicas valida contra la memoria total; acá alcanza con la partición más grande
        super().__init__(trabajos, estrategia, tabla.mas_grande, seleccion=seleccion, carga=carga, liberacion=liberacion)
        self._tabla = tabla
        self._fragmentacion_interna = 0

    @property
    def fragmentacion_interna(self):
        """ME-31: lo que cada trabajo no usa de su partición, por cada tick que la ocupa."""
        return self._fragmentacion_interna

    @property
    def fragmentacion_total(self):
        return self.fragmentacion + self.fragmentacion_interna

    def _ejecutar_intervalo(self):
        # A diferencia de la externa (ME-11), cuenta hasta que el trabajo libera su partición
        self._fragmentacion_interna += self._tabla.interna()
        super()._ejecutar_intervalo()
