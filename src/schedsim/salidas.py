from schedsim.eventos import Causa, TipoEvento

FRASES = {
    TipoEvento.ARRIBO: "arriba al sistema",
    TipoEvento.ADMITIR: "se incorpora al sistema (fin del TIP): Nuevo → Listo",
    TipoEvento.DESPACHAR: "es despachado (fin del TCP): Listo → Ejecutando",
    TipoEvento.ESPERAR_EVENTO: "completa su ráfaga de CPU y pide E/S: Ejecutando → Bloqueado",
    TipoEvento.OCURRE_EVENTO: "termina su operación de E/S",
    TipoEvento.ATENCION_INTERRUPCION_ES: "el SO atiende la interrupción de E/S: Bloqueado → Listo",
    TipoEvento.LIBERAR: "completa su última ráfaga (empieza el TFP): Ejecutando → Terminado",
    TipoEvento.FIN_PROCESO: "termina el proceso (fin del TFP)",
}

FRASES_TIEMPO_AGOTADO = {
    Causa.QUANTUM: "se agota su quantum: Ejecutando → Listo",
    Causa.APROPIACION: "es desalojado por apropiación: Ejecutando → Listo",
}


def describir_evento(evento, nombre):
    if evento.tipo == TipoEvento.TIEMPO_AGOTADO:
        frase = FRASES_TIEMPO_AGOTADO[evento.causa]
    else:
        frase = FRASES[evento.tipo]
    return f"t={evento.tick:>3} | {nombre} | {frase}"


def formatear_eventos(eventos, procesos):
    ancho = max(len(p.nombre) for p in procesos)
    nombres = {p.pid: p.nombre.ljust(ancho) for p in procesos}
    return "\n".join(describir_evento(e, nombres[e.pid]) for e in eventos) + "\n"


def formatear_resultados(metricas):
    tanda = metricas.retorno_tanda
    lineas = [
        "Por proceso",
        f"{'Proceso':<10}{'TRp':>6}{'TRn':>8}{'Listo':>7}",
    ]
    for m in metricas.procesos:
        lineas.append(
            f"{m.nombre:<10}{m.retorno:>6}{m.retorno_normalizado:>8.2f}{m.tiempo_listo:>7}"
        )
    lineas += [
        "",
        "Tanda",
        f"TRt = {tanda}",
        f"TMRt = {metricas.retorno_medio:.2f}",
        "",
        "Uso de CPU",
        _fila_cpu("Desocupada", metricas.cpu_desocupada, tanda),
        _fila_cpu("SO", metricas.cpu_so, tanda),
        _fila_cpu("Procesos", metricas.cpu_procesos, tanda),
    ]
    return "\n".join(lineas) + "\n"


def _fila_cpu(etiqueta, ticks, total):
    porcentaje = 100 * ticks / total
    return f"{etiqueta:<12}{ticks:>5} ticks{porcentaje:>8.2f} %"