from schedsim.process import Proceso, TipoRafaga


def cargar_archivo(ruta):
    with open(ruta, encoding="utf-8") as archivo:
        return leer_procesos(archivo)


def leer_procesos(lineas):
    procesos = []
    for linea in lineas:
        if not linea.strip():
            continue
        procesos.append(_leer_linea(linea, len(procesos) + 1))
    return procesos


def _leer_linea(linea, pid):
    campos = [campo.strip() for campo in linea.split(",")]
    nombre, *numeros = campos
    arribo, cantidad, cpu, es, prioridad = (int(c) for c in numeros)
    return Proceso(
        pid=pid,
        nombre=nombre,
        tiempo_llegada=arribo,
        prioridad=prioridad,
        rafagas=_expandir_rafagas(cantidad,cpu,es),
    )


def _expandir_rafagas(cantidad, cpu, es):
    rafagas = []
    for i in range(cantidad):
        if i > 0:
            rafagas.append((TipoRafaga.IO, es))
        rafagas.append((TipoRafaga.CPU, cpu))
    return rafagas
        