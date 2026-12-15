from collections import deque
from dataclasses import dataclass
from enum import Enum, auto

from schedsim.eventos import Evento, TipoEvento
from schedsim.process import EstadoProceso, Proceso, ResultadoTick


ESTADO_TRAS_EVENTO = {
    TipoEvento.ADMITIR: EstadoProceso.LISTO,
    TipoEvento.DESPACHAR: EstadoProceso.EJECUTANDO,
    TipoEvento.TIEMPO_AGOTADO: EstadoProceso.LISTO,
    TipoEvento.ESPERAR_EVENTO: EstadoProceso.BLOQUEADO,
    TipoEvento.OCURRE_EVENTO: EstadoProceso.LISTO,
    TipoEvento.LIBERAR: EstadoProceso.TERMINADO,
}


class TipoTarea(Enum):
    TIP = auto()
    TFP = auto()
    TCP = auto()


class UsoCPU(Enum):
    DESOCUPADA = auto()
    SO = auto()
    PROCESO = auto()


@dataclass(frozen=True)
class RegistroTick:
    tick: int
    cpu: UsoCPU
    pid: int | None
    tarea: TipoTarea | None
    estados: dict
    cola: tuple = ()            # pids en la cola de listos, en orden
    restantes: dict = None      # pid -> lo que le falta a su ráfaga actual (CPU o E/S)
    rafagas: dict = None        # pid -> índice de su ráfaga actual
    ticks_en_cpu: int = 0       # cuánto lleva en CPU el proceso que corre (para RR)


@dataclass
class TareaSO:
    tipo: TipoTarea
    proceso: Proceso
    restante: int


class Motor:
    def __init__(self, procesos, planificador, *, tip, tfp, tcp):
        self._procesos = list(procesos)
        self._planificador = planificador
        self._duraciones = {
            TipoTarea.TIP: tip,
            TipoTarea.TFP: tfp,
            TipoTarea.TCP: tcp,
        }
        self._eventos = []
        self._t = 0
        self._tareas = deque()
        self._corriendo = None
        self._despachando = False
        self._resultado = None
        self._terminados = 0
        self._bloqueados = []
        self._fin_es = []
        self._ticks_en_cpu = 0
        self._historial = []

    def ejecutar(self, hasta=None):
        while True:
            self._procesar_instante()
            if self._terminados == len(self._procesos) or self._t == hasta:
                return self._eventos
            self._ejecutar_intervalo()
            self._t += 1

    @property
    def historial(self):
        return tuple(self._historial)

    def _registrar(self, tipo, proceso, causa=None):
        self._eventos.append(Evento(self._t, tipo, proceso.pid, causa))
        if tipo in ESTADO_TRAS_EVENTO:
            proceso.cambiar_estado(ESTADO_TRAS_EVENTO[tipo])

    def _procesar_instante(self):
        # Tareas del SO que terminaron en el intervalo anterior
        self._completar_tareas()

        # 1. Corriendo -> Terminado
        if self._resultado == ResultadoTick.TERMINADO:
            self._registrar(TipoEvento.LIBERAR, self._corriendo)
            self._encolar_tarea(TipoTarea.TFP, self._corriendo)
            self._corriendo = None
            self._resultado = None

        # 2. Corriendo -> Bloqueado
        if self._resultado == ResultadoTick.PIDE_ES:
            self._registrar(TipoEvento.ESPERAR_EVENTO, self._corriendo)
            self._bloqueados.append(self._corriendo)
            self._corriendo = None
            self._resultado = None

        # 3. Corriendo -> Listo (quantum)
        self._revisar_desalojo()

        # 4. Bloqueado -> Listo
        for p in sorted(self._fin_es, key=lambda p: p.pid):
            self._registrar(TipoEvento.OCURRE_EVENTO, p)
            self._registrar(TipoEvento.ATENCION_INTERRUPCION_ES, p)
            self._planificador.agregar_listo(p)
        self._fin_es = []

        # 5. Nuevo -> Listo
        for p in self._procesos:
            if p.tiempo_llegada == self._t:
                self._registrar(TipoEvento.ARRIBO, p)
                self._encolar_tarea(TipoTarea.TIP, p)

        # M1: apropiación por los que acaban de entrar a listos
        self._revisar_desalojo()

        # 6. Despacho
        if self._corriendo is None and not self._despachando:
            p = self._planificador.elegir_proximo()
            if p is not None:
                self._despachando = True
                self._encolar_tarea(TipoTarea.TCP, p)

    def _revisar_desalojo(self):
        if self._corriendo is None:
            return
        causa = self._planificador.debe_desalojar(self._corriendo, self._ticks_en_cpu)
        if causa is not None:
            self._registrar(TipoEvento.TIEMPO_AGOTADO, self._corriendo, causa)
            self._planificador.agregar_listo(self._corriendo)
            self._corriendo = None
            self._resultado = None

    def _encolar_tarea(self, tipo, proceso):
        self._tareas.append(TareaSO(tipo, proceso, self._duraciones[tipo]))
        self._completar_tareas()

    def _completar_tareas(self):
        while self._tareas and self._tareas[0].restante == 0:
            tarea = self._tareas.popleft()
            self._aplicar_fin_de_tarea(tarea)

    def _aplicar_fin_de_tarea(self, tarea):
        p = tarea.proceso
        if tarea.tipo == TipoTarea.TIP:
            self._registrar(TipoEvento.ADMITIR, p)
            self._planificador.agregar_listo(p)
        elif tarea.tipo == TipoTarea.TCP:
            self._registrar(TipoEvento.DESPACHAR, p)
            self._corriendo = p
            self._despachando = False
            self._ticks_en_cpu = 0
        else:  # TFP
            self._registrar(TipoEvento.FIN_PROCESO, p)
            self._terminados += 1

    def _ejecutar_intervalo(self):
        self._anotar_tick()

        # CPU
        if self._tareas:
            self._tareas[0].restante -= 1
        elif self._corriendo is not None:
            self._resultado = self._corriendo.consumir_tick()
            self._ticks_en_cpu += 1

        # E/S: cada bloqueado avanza por su cuenta
        for p in list(self._bloqueados):
            if p.consumir_tick() == ResultadoTick.ES_COMPLETADA:
                self._bloqueados.remove(p)
                self._fin_es.append(p)

    def _anotar_tick(self):
        if self._tareas:
            tarea = self._tareas[0]
            uso, pid, tipo_tarea = UsoCPU.SO, tarea.proceso.pid, tarea.tipo
        elif self._corriendo is not None:
            uso, pid, tipo_tarea = UsoCPU.PROCESO, self._corriendo.pid, None
        else:
            uso, pid, tipo_tarea = UsoCPU.DESOCUPADA, None, None
        estados = {p.pid: p.estado for p in self._procesos}
        self._historial.append(RegistroTick(
            self._t, uso, pid, tipo_tarea, estados,
            cola=tuple(p.pid for p in self._planificador.listos),
            restantes={p.pid: p.restante for p in self._procesos},
            rafagas={p.pid: p.indice_rafaga for p in self._procesos},
            ticks_en_cpu=self._ticks_en_cpu if self._corriendo is not None else 0,
        ))
