from schedsim.process import Proceso, TipoRafaga


def cargar_archivo(ruta):
    with open(ruta, encoding="utf-8") as archivo:
        return leer_procesos(archivo)


def leer_procesos(lineas):
    procesos = []
    nombres = set()
    for numero,linea in enumerate(lineas, start=1):
        if not linea.strip():
            continue
        proceso = _leer_linea(linea, numero, len(procesos) + 1)
        if proceso.nombre in nombres:
            raise ValueError(f"línea {numero}: el nombre {proceso.nombre} está repetido")
        nombres.add(proceso.nombre)
        procesos.append(proceso)
    return procesos


def _leer_linea(linea, numero, pid):
    campos = [campo.strip() for campo in linea.split(",")]
    if len(campos) != 6:
        raise ValueError(f"línea {numero}: se esperaban 6 campos y hay {len(campos)}")
    nombre, *numeros = campos
    try:
        arribo, cantidad, cpu, es, prioridad = (int(c) for c in numeros)
    except ValueError:
        raise ValueError(
            f"línea {numero}: arribo, ráfagas, duraciones y prioridad deben ser enteros"
        ) from None
    if cantidad < 1:
        raise ValueError(f"línea {numero}: la cantidad de ráfagas debe ser al menos 1")
    if cpu < 1:
        raise ValueError(f"línea {numero}: la duración de CPU debe ser al menos 1")
    if cantidad > 1 and es < 1:
        raise ValueError(f"línea {numero}: la duración de E/S debe ser al menos 1")
    try:
        return Proceso(
            pid=pid,
            nombre=nombre,
            tiempo_llegada=arribo,
            prioridad=prioridad,
            rafagas=_expandir_rafagas(cantidad,cpu,es),
        )
    except ValueError as error:
        raise ValueError(f"línea {numero}: {error}") from None


def _expandir_rafagas(cantidad, cpu, es):
    rafagas = []
    for i in range(cantidad):
        if i > 0:
            rafagas.append((TipoRafaga.IO, es))
        rafagas.append((TipoRafaga.CPU, cpu))
    return rafagas
        