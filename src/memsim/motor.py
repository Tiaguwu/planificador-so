from collections import deque
from dataclasses import dataclass
from enum import Enum, auto

from memsim.particiones import TablaParticiones


class TipoEvento(Enum):
    ARRIBO = auto()
    SELECCION = auto()
    CARGA = auto()
    FIN_TRABAJO = auto()
    LIBERACION = auto()


@dataclass(frozen=True)
class Evento:
    tick: int
    tipo: TipoEvento
    trabajo: str
    particion: int | None = None
    tabla: tuple | None = None
    huecos: tuple | None = None


class EstadoTrabajo(Enum):
    NUEVO = auto()
    EN_ESPERA = auto()
    SELECCIONANDO = auto()
    CARGANDO = auto()
    EN_MEMORIA = auto()
    LIBERANDO = auto()
    TERMINADO = auto()


class TipoTarea(Enum):
    SELECCION = auto()
    CARGA = auto()
    LIBERACION = auto()


@dataclass(frozen=True)
class RegistroTick:
    tick: int
    tarea: TipoTarea | None
    trabajo_tarea: str | None
    estados: dict
    tabla: tuple
    cola: tuple = ()
    restantes: dict = None


@dataclass
class TareaSO:
    tipo: TipoTarea
    trabajo: object
    restante: int


class Motor:
    def __init__(self, trabajos, estrategia, memoria, *, seleccion, carga, liberacion):
        self._trabajos = list(trabajos)
        self._estrategia = estrategia
        self._tabla = TablaParticiones(memoria)
        for t in self._trabajos:
            if t.memoria > memoria:
                raise ValueError(f"el trabajo {t.nombre} pide {t.memoria} y la memoria es de {memoria}")
        self._duraciones = {
            TipoTarea.SELECCION: seleccion,
            TipoTarea.CARGA: carga,
            TipoTarea.LIBERACION: liberacion,
        }
        self._t = 0
        self._eventos = []
        self._cola = deque()
        self._tareas = deque()
        self._seleccionando = False
        self._ultima_seleccion = None  # instante en que empezó la última selección (ME-29)
        self._estados = {t.nombre: EstadoTrabajo.NUEVO for t in self._trabajos}
        self._restante = {}
        self._fin_pendientes = []
        self._terminados = 0
        self._fragmentacion = 0
        self._libre_acumulado = 0      # memoria libre sumada desde que entró el primero
        self._entro_alguno = False
        self._historial = []

    @property
    def fragmentacion(self):
        return self._fragmentacion

    @property
    def historial(self):
        return tuple(self._historial)

    def ejecutar(self):
        while True:
            self._procesar_instante()
            if self._terminados == len(self._trabajos):
                return self._eventos
            self._ejecutar_intervalo()
            self._t += 1

    def _registrar(self, tipo, trabajo, particion=None, con_tabla=False, huecos=None):
        tabla = self._tabla.particiones if con_tabla else None
        self._eventos.append(Evento(self._t, tipo, trabajo.nombre, particion, tabla, huecos))

    # ---------- Instante t ----------

    def _procesar_instante(self):
        # Tareas del SO que terminaron en el intervalo anterior
        self._completar_tareas()

        # 1. Trabajos que cumplieron su duración: se libera su partición
        for trabajo in self._fin_pendientes:
            self._registrar(TipoEvento.FIN_TRABAJO, trabajo)
            self._estados[trabajo.nombre] = EstadoTrabajo.LIBERANDO
            self._encolar_tarea(TipoTarea.LIBERACION, trabajo)
        self._fin_pendientes = []

        # 2. Arribos
        for trabajo in self._trabajos:
            if trabajo.arribo == self._t:
                self._registrar(TipoEvento.ARRIBO, trabajo)
                self._estados[trabajo.nombre] = EstadoTrabajo.EN_ESPERA
                self._cola.append(trabajo)

        # 3. Selección
        self._intentar_seleccion()

    def _intentar_seleccion(self):
        # Como máximo una selección por instante, aunque dure 0 (ME-29)
        if self._ultima_seleccion == self._t:
            return
        if not self._seleccionando and self._cola and self._entra(self._cola[0]):
            trabajo = self._cola.popleft()
            self._seleccionando = True
            self._ultima_seleccion = self._t
            self._estados[trabajo.nombre] = EstadoTrabajo.SELECCIONANDO
            self._encolar_tarea(TipoTarea.SELECCION, trabajo)

    def _entra(self, trabajo):
        return any(p.libre and p.tamanio >= trabajo.memoria for p in self._tabla.particiones)

    # ---------- Tareas del SO ----------

    def _encolar_tarea(self, tipo, trabajo):
        self._tareas.append(TareaSO(tipo, trabajo, self._duraciones[tipo]))
        self._completar_tareas()

    def _completar_tareas(self):
        while self._tareas and self._tareas[0].restante == 0:
            tarea = self._tareas.popleft()
            self._aplicar_fin_de_tarea(tarea)

    def _aplicar_fin_de_tarea(self, tarea):
        trabajo = tarea.trabajo
        if tarea.tipo == TipoTarea.SELECCION:
            huecos = tuple(p for p in self._tabla.particiones if p.libre)
            id_particion = self._estrategia.elegir(self._tabla.particiones, trabajo.memoria)
            self._tabla.asignar(id_particion, trabajo.nombre, trabajo.memoria)
            self._registrar(TipoEvento.SELECCION, trabajo, id_particion, con_tabla=True, huecos=huecos)
            # Cada vez que entra un trabajo, el índice queda en lo sumado hasta acá: al final, hasta que entró el último
            self._fragmentacion = self._libre_acumulado
            self._entro_alguno = True
            self._seleccionando = False
            self._estados[trabajo.nombre] = EstadoTrabajo.CARGANDO
            self._encolar_tarea(TipoTarea.CARGA, trabajo)
        elif tarea.tipo == TipoTarea.CARGA:
            self._registrar(TipoEvento.CARGA, trabajo)
            self._estados[trabajo.nombre] = EstadoTrabajo.EN_MEMORIA
            self._restante[trabajo.nombre] = trabajo.duracion
        else:  # LIBERACION
            self._tabla.liberar(trabajo.nombre)
            self._registrar(TipoEvento.LIBERACION, trabajo, con_tabla=True)
            self._estados[trabajo.nombre] = EstadoTrabajo.TERMINADO
            self._terminados += 1

    # ---------- Intervalo [t, t+1) ----------

    def _ejecutar_intervalo(self):
        self._anotar_tick()

        # ME-11: desde que entra el primer trabajo, se suma la memoria libre de cada intervalo
        if self._entro_alguno:
            self._libre_acumulado += sum(p.tamanio for p in self._tabla.particiones if p.libre)

        if self._tareas:
            self._tareas[0].restante -= 1

        for trabajo in self._trabajos:
            if self._estados[trabajo.nombre] == EstadoTrabajo.EN_MEMORIA:
                self._restante[trabajo.nombre] -= 1
                if self._restante[trabajo.nombre] == 0:
                    self._fin_pendientes.append(trabajo)

    def _anotar_tick(self):
        if self._tareas:
            tarea, trabajo_tarea = self._tareas[0].tipo, self._tareas[0].trabajo.nombre
        else:
            tarea, trabajo_tarea = None, None
        self._historial.append(
            RegistroTick(
                self._t, tarea, trabajo_tarea, dict(self._estados), self._tabla.particiones,
                cola=tuple(t.nombre for t in self._cola),
                restantes=dict(self._restante_en_memoria()),
            )
        )

    def _restante_en_memoria(self):
        for trabajo in self._trabajos:
            if self._estados[trabajo.nombre] == EstadoTrabajo.EN_MEMORIA:
                yield trabajo.nombre, self._restante[trabajo.nombre]
