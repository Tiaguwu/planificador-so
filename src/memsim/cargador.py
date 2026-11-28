from memsim.trabajo import Trabajo


def cargar_archivo(ruta):
    with open(ruta, encoding="utf-8") as archivo:
        return leer_trabajos(archivo)


def leer_trabajos(lineas):
    trabajos = []
    nombres = set()
    for numero, linea in enumerate(lineas, start=1):
        if not linea.strip():
            continue
        trabajo = _leer_linea(linea, numero)
        if trabajo.nombre in nombres:
            raise ValueError(f"línea {numero}: el nombre {trabajo.nombre} está repetido")
        nombres.add(trabajo.nombre)
        trabajos.append(trabajo)
    return trabajos


def _leer_linea(linea, numero):
    campos = [campo.strip() for campo in linea.split(",")]
    if len(campos) != 4:
        raise ValueError(f"línea {numero}: se esperaban 4 campos y hay {len(campos)}")
    nombre, *numeros = campos
    try:
        arribo, duracion, memoria = (int(c) for c in numeros)
    except ValueError:
        raise ValueError(f"línea {numero}: arribo, duración y memoria deben ser enteros") from None
    try:
        return Trabajo(nombre, arribo, duracion, memoria)
    except ValueError as error:
        raise ValueError(f"línea {numero}: {error}") from None