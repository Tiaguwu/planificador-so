import sys
from pathlib import Path

from memsim.cargador import cargar_archivo
from memsim.estrategias import BestFit, FirstFit, NextFit, WorstFit
from memsim.metricas import calcular_metricas
from memsim.motor import Motor
from memsim.salidas import formatear_eventos, formatear_resultados
from schedsim.programa import pedir_entero

ESTRATEGIAS = {
    "a": "First-fit",
    "b": "Best-fit",
    "c": "Next-fit",
    "d": "Worst-fit",
}


def pedir_memoria(trabajos, leer=input):
    mas_grande = max(trabajos, key=lambda t: t.memoria)
    while True:
        memoria = pedir_entero("Tamaño de la memoria para usuarios: ", 1, leer)
        if memoria >= mas_grande.memoria:
            return memoria
        print(f"  El trabajo {mas_grande.nombre} pide {mas_grande.memoria}: la memoria tiene que ser al menos de ese tamaño.")


def pedir_estrategia(leer=input):
    print("Estrategias de asignación:")
    for letra, nombre in ESTRATEGIAS.items():
        print(f"  {letra}) {nombre}")
    while True:
        opcion = leer("Elegí una opción (a-d): ").strip().lower()
        if opcion in ESTRATEGIAS:
            return opcion
        print("  Opción inválida.")


def crear_estrategia(opcion):
    if opcion == "a":
        return FirstFit()
    if opcion == "b":
        return BestFit()
    if opcion == "c":
        return NextFit()
    if opcion == "d":
        return WorstFit()
    raise ValueError(f"opción de estrategia desconocida: {opcion}")


def ejecutar_tanda(ruta, trabajos, estrategia, memoria, *, seleccion, carga, liberacion):
    motor = Motor(trabajos, estrategia, memoria, seleccion=seleccion, carga=carga, liberacion=liberacion)
    eventos = motor.ejecutar()
    metricas = calcular_metricas(eventos, trabajos, motor.fragmentacion)
    resultados = formatear_resultados(metricas)

    base = Path(ruta).with_suffix("")
    Path(f"{base}_eventos.txt").write_text(formatear_eventos(eventos, trabajos), encoding="utf-8")
    Path(f"{base}_resultados.txt").write_text(resultados, encoding="utf-8")
    return resultados


def main():
    if len(sys.argv) > 1:
        ruta = sys.argv[1]
    else:
        ruta = input("Archivo de la tanda: ").strip()

    try:
        trabajos = cargar_archivo(ruta)
    except (OSError, ValueError) as error:
        print(f"Error al leer {ruta}: {error}")
        sys.exit(1)
    if not trabajos:
        print(f"Error al leer {ruta}: el archivo no tiene trabajos")
        sys.exit(1)
    print(f"Se leyeron {len(trabajos)} trabajos de {ruta}.\n")

    memoria = pedir_memoria(trabajos)
    opcion = pedir_estrategia()
    seleccion = pedir_entero("Tiempo de selección de partición: ", 0)
    carga = pedir_entero("Tiempo de carga promedio: ", 0)
    liberacion = pedir_entero("Tiempo de liberación de partición: ", 0)

    resultados = ejecutar_tanda(
        ruta, trabajos, crear_estrategia(opcion), memoria,
        seleccion=seleccion, carga=carga, liberacion=liberacion,
    )

    print()
    print(resultados)
    print(f"Eventos y resultados guardados junto a {ruta}.")