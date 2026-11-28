# schedsim

Simulador de planificación de procesos para un sistema multiprogramado y monoprocesador, hecho para la materia Sistemas Operativos.

Simula una tanda de procesos tick a tick con ráfagas de CPU y de E/S, y tiene en cuenta los tiempos que usa el sistema operativo para aceptar procesos (TIP), terminarlos (TFP) y conmutar entre ellos (TCP). Al terminar, informa los eventos ocurridos y los indicadores de cada proceso, de la tanda y del uso de la CPU.

Políticas disponibles:

- FCFS (First Come First Served)
- Prioridad externa (apropiativa)
- Round Robin
- SPN (Shortest Process Next)
- SRTN (Shortest Remaining Time Next, apropiativa)

## Requisitos

- Python 3.10 o superior
- pytest, para correr los tests
- Flask, solo para la interfaz web (opcional)

## Instalación

Desde la carpeta del proyecto:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
pip install pytest
pip install flask        # solo si vas a usar la interfaz web
```

`pip install -e .` instala el paquete en modo editable: los cambios en `src/` se ven sin reinstalar.

## Uso por terminal

Este es el programa que pide la consigna.

```bash
python -m schedsim tanda1.txt
```

Si no se indica el archivo, el programa lo pide. Después de leerlo, pide por teclado:

1. la política (a–e);
2. TIP, TFP y TCP (enteros ≥ 0);
3. el quantum (entero ≥ 1), solo si se eligió Round Robin.

Si un dato es inválido, se vuelve a pedir. Si el archivo tiene errores, se muestra la línea con el problema y el programa termina con código 1.

### Formato del archivo de entrada

Un proceso por línea, con los campos separados por comas:

```
nombre, arribo, ráfagas de CPU, duración de CPU, duración de E/S, prioridad
```

Ejemplo (`tanda1.txt`):

```
A,0,2,3,2,1
B,1,1,4,0,50
C,2,1,1,0,10
```

- `A,0,2,3,2,1` es un proceso que llega en t = 0, con 2 ráfagas de CPU de 3 y una E/S de 2 entre ellas (CPU 3, E/S 2, CPU 3), y prioridad 1.
- Todas las ráfagas de CPU de un proceso duran lo mismo, y todas sus E/S también.
- Siempre hay una E/S menos que ráfagas de CPU: con una sola ráfaga de CPU, la duración de E/S no se usa (puede ser 0).
- La prioridad va de 1 a 100; el número mayor es el de mayor prioridad.
- Se ignoran las líneas vacías y los espacios alrededor de las comas. Los nombres no pueden repetirse.

### Salidas

Junto al archivo de entrada se generan dos archivos:

- `tanda1_eventos.txt`: todos los eventos con el tick en que ocurren (arribo, incorporación al sistema, despacho, fin de ráfaga, quantum agotado, desalojo, fin de E/S, atención de la interrupción, terminación).
- `tanda1_resultados.txt`: los indicadores, que también se muestran por pantalla.

Indicadores:

- **Por proceso:** tiempo de retorno (TRp), tiempo de retorno normalizado (TRn) y tiempo en estado listo.
- **De la tanda:** tiempo de retorno (TRt) y tiempo medio de retorno (TMRt).
- **De la CPU:** tiempo desocupada, usada por el SO y usada por los procesos, en ticks y en porcentaje de TRt.

## Interfaz web (extra)

```bash
python -m schedsim.servidor
```

Después abrí http://127.0.0.1:5000 en el navegador. Con `Ctrl+C` se detiene el servidor.

La página usa el mismo motor que el programa de terminal y permite:

- cargar los procesos con un editor (con ráfagas de distinta duración) o en el formato del archivo;
- cambiar la política y los tiempos del SO, y ver el resultado recalculado al instante;
- ver el diagrama de Gantt y reproducir la simulación tick a tick, con el estado de la CPU y de cada proceso en cada tick;
- comparar las cinco políticas con los mismos datos.

## Criterios de la simulación

La consigna fija algunas reglas; las demás son decisiones del proyecto, registradas en el documento de diseño.

**Fijadas por la consigna:**

- Orden de los eventos de un mismo tick: Corriendo → Terminado, Corriendo → Bloqueado, Corriendo → Listo, Bloqueado → Listo, Nuevo → Listo y, por último, el despacho.
- Todo despacho paga un TCP, incluido el primero. En Round Robin, si un único proceso agota su quantum, pasa a listo y vuelve a despacharse con un TCP.
- Bloqueado → Listo es instantáneo y no consume tiempo.
- En Round Robin, que otro proceso vuelva de E/S no corta el quantum del que corre.
- Prioridad externa y SRTN son apropiativas: el desalojado conserva lo que le falta de la ráfaga.
- Un proceso no cuenta tiempo en listo hasta cumplir su TIP.
- TRp va desde el arribo hasta el final de su TFP. TRn = TRp / tiempo de CPU. TRt va desde el primer arribo hasta el final del último TFP.

**Decisiones del proyecto (donde la consigna no dice nada):**

- **TIP:** cuando llega un proceso, el SO interrumpe al que está corriendo para hacer el TIP; si después nadie lo desaloja, el interrumpido sigue sin pagar TCP. *Pendiente de confirmar con la cátedra.*
- Si llegan varios procesos en el mismo tick, cada uno paga su TIP, en el orden del archivo.
- Las tareas del SO (TIP, TFP y TCP) se hacen de a una, en el orden en que se encolaron.
- La apropiación provocada por un proceso que entra a listos se evalúa en el mismo tick.
- Un proceso cuenta tiempo en listo durante el TCP de su propio despacho.
- E/S con dispositivos independientes: cada proceso bloqueado empieza su E/S de inmediato.
- SPN elige por la duración de la próxima ráfaga de CPU; SRTN, por lo que le falta a la ráfaga actual.
- Desempates: en Prioridad gana el que llegó antes a la cola de listos; en SPN y SRTN, el de mayor prioridad y después el que llegó antes; en FCFS y Round Robin manda el orden de la cola.
- Los porcentajes de CPU se calculan sobre TRt.

## Estructura del proyecto

```
src/schedsim/
    process.py       Proceso, ráfagas, estados y transiciones válidas
    eventos.py       Tipos de evento y causas de desalojo
    planificador.py  FCFS, Round Robin, SPN, SRTN y Prioridad
    motor.py         Simulación tick a tick con TIP, TFP y TCP
    cargador.py      Lectura del archivo de entrada
    metricas.py      Cálculo de los indicadores
    salidas.py       Archivo de eventos y tabla de resultados
    programa.py      Programa de terminal
    web.py           Simulación y comparación en formato JSON
    servidor.py      Servidor Flask de la interfaz web
    static/          Página web
tests/               Tests con pytest
```

## Tests

```bash
pytest -v
```

El proyecto se desarrolló con TDD. Los escenarios del motor se calcularon a mano antes de escribir cada test.