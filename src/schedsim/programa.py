import sys
from pathlib import Path

from schedsim.cargador import cargar_archivo
from schedsim.metricas import calcular_metricas
from schedsim.motor import Motor
from schedsim.planificador import FCFS, SPN, SRTN, Prioridad, RoundRobin
from schedsim.salidas import formatear_eventos, formatear_resultados

POLITICAS = {
    "a": "FCFS (First Come First Served)",
    "b": "Prioridad externa",
    "c": "Round Robin",
    "d": "SPN (Shortest Process Next)",
    "e": "SRTN (Shortest Remaining Time Next)",
}


def pedir_entero(mensaje, minimo, leer=input):
    while True:
        texto = leer(mensaje).strip()
        try:
            valor = int(texto)
        except ValueError:
            print(f"  '{texto}' no es un número entero.")
            continue
        if valor < minimo:
            print(f"  Tiene que ser mayor o igual que {minimo}.")
            continue
        return valor


def pedir_politica(leer=input):
    print("Políticas de planificación:")
    for letra, nombre in POLITICAS.items():
        print(f"  {letra}) {nombre}")
    while True:
        opcion = leer("Elegí una opción (a-e): ").strip().lower()
        if opcion in POLITICAS:
            return opcion
        print("  Opción inválida.")


def crear_planificador(opcion, quantum=None):
    if opcion == "a":
        return FCFS()
    if opcion == "b":
        return Prioridad()
    if opcion == "c":
        return RoundRobin(quantum)
    if opcion == "d":
        return SPN()
    if opcion == "e":
        return SRTN()
    raise ValueError(f"opción de política desconocida: {opcion}")


def ejecutar_tanda(ruta, procesos, planificador, *, tip, tfp, tcp):
    eventos = Motor(procesos, planificador, tip=tip, tfp=tfp, tcp=tcp).ejecutar()
    metricas = calcular_metricas(eventos, procesos, tip=tip, tfp=tfp, tcp=tcp)
    resultados = formatear_resultados(metricas)

    base = Path(ruta).with_suffix("")
    Path(f"{base}_eventos.txt").write_text(
        formatear_eventos(eventos, procesos), encoding="utf-8"
    )
    Path(f"{base}_resultados.txt").write_text(resultados, encoding="utf-8")
    return resultados


def main():
    if len(sys.argv) > 1:
        ruta = sys.argv[1]
    else:
        ruta = input("Archivo de la tanda: ").strip()
    
    try:
        procesos = cargar_archivo(ruta)
    except (OSError, ValueError) as error:
        print(f"Error al leer {ruta}: {error}")
        sys.exit(1)
    if not procesos:
        print(f"Error al leer {ruta}: el archivo no tiene procesos")
        sys.exit(1)
    print(f"Se leyeron {len(procesos)} procesos de {ruta}.\n")

    opcion = pedir_politica()
    tip = pedir_entero("TIP (tiempo de ingreso de proceso): ", 0)
    tfp = pedir_entero("TFP (tiempo de finalización de proceso): ", 0)
    tcp = pedir_entero("TCP (tiempo de conmutacion entre procesos): ", 0)
    quantum = pedir_entero("Quantum: ", 1) if opcion == "c" else None

    planificador = crear_planificador(opcion, quantum)
    resultados = ejecutar_tanda(ruta, procesos, planificador, tip=tip, tfp=tfp, tcp=tcp)

    print()
    print(resultados)
    print(f"Eventos y resultados guardados junto a {ruta}.")
