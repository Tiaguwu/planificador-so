from memsim.motor import TipoEvento

FRASES = {
    TipoEvento.ARRIBO: "arriba al sistema",
    TipoEvento.SELECCION: "se le asigna la partición {particion} (fin de la selección)",
    TipoEvento.CARGA: "termina de cargarse en memoria",
    TipoEvento.FIN_TRABAJO: "termina su ejecución",
    TipoEvento.LIBERACION: "se libera su partición (fin de la liberación)",
}


def describir_evento(evento, nombre):
    frase = FRASES[evento.tipo].format(particion=evento.particion)
    return f"t={evento.tick:>3} | {nombre} | {frase}"


def formatear_tabla(particiones, sangria=""):
    lineas = [f"{sangria}{'id':>3}  {'inicio':>7}  {'tamaño':>7}  estado"]
    for p in particiones:
        estado = "libre" if p.libre else f"ocupada ({p.trabajo})"
        lineas.append(f"{sangria}{p.id:>3}  {p.inicio:>7}  {p.tamanio:>7}  {estado}")
    return "\n".join(lineas)


def formatear_eventos(eventos, trabajos):
    ancho = max(len(t.nombre) for t in trabajos)
    lineas = []
    for e in eventos:
        lineas.append(describir_evento(e, e.trabajo.ljust(ancho)))
        if e.tabla is not None:
            lineas.append(formatear_tabla(e.tabla, sangria="        "))
    return "\n".join(lineas) + "\n"


def formatear_resultados(metricas):
    lineas = ["Por trabajo", f"{'Trabajo':<10}{'Retorno':>8}"]
    for m in metricas.trabajos:
        lineas.append(f"{m.nombre:<10}{m.retorno:>8}")
    lineas += [
        "",
        "Tanda",
        f"TRt  = {metricas.retorno_tanda}",
        f"TMRt = {metricas.retorno_medio:.2f}",
        f"Índice de fragmentación externa = {metricas.fragmentacion}",
    ]
    return "\n".join(lineas) + "\n"