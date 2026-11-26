from schedsim.eventos import Evento, TipoEvento
from schedsim.process import ResultadoTick


class Motor:
    def __init__(self, procesos, planificador, *, tip, tfp, tcp):
        self._procesos = list(procesos)
        self._planificador = planificador
        self._tip = tip
        self._tfp = tfp
        self._tcp = tcp
        self._eventos = []
        self._t = 0
        self._corriendo = None
        self._resultado = None
        self._terminados = 0
    
    def ejecutar(self):
        while True:
            self._procesar_instante()
            if self._terminados == len(self._procesos):
                return self._eventos
            self._ejecutar_intervalo()
            self._t += 1
    
    def _registrar(self, tipo, proceso):
        self._eventos.append(Evento(self._t, tipo, proceso.pid))
    

    def _procesar_instante(self):
        # 1. Corriendo -> Terminado
        if self._resultado == ResultadoTick.TERMINADO:
            self._registrar(TipoEvento.LIBERAR, self._corriendo)
            self._registrar(TipoEvento.FIN_PROCESO, self._corriendo)  # TFP = 0 por ahora
            self._terminados += 1
            self._corriendo = None
            self._resultado = None
        
        # 5. Nuevo -> Listo
        for p in self._procesos:
            if p.tiempo_llegada == self._t:
                self._registrar(TipoEvento.ARRIBO, p)
                self._registrar(TipoEvento.ADMITIR, p)  # TIP = 0 por ahora
                self._planificador.agregar_listo(p)
        
        # 6. Despacho
        if self._corriendo is None:
            p = self._planificador.elegir_proximo()
            if p is not None:
                self._registrar(TipoEvento.DESPACHAR, p)  # TCP = 0 por ahora
                self._corriendo = p
        
    def _ejecutar_intervalo(self):
        if self._corriendo is not None:
            self._resultado = self._corriendo.consumir_tick()
