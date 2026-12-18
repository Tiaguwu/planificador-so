# Simuladores de Sistemas Operativos

Cuatro simuladores web interactivos para enseñar Sistemas Operativos: muestran paso a paso qué decide cada algoritmo y por qué. Los desarrollé para que la cátedra de Sistemas Operativos de la Universidad Nacional de Tierra del Fuego, Antártida e Islas del Atlántico Sur (UNTDF) los use en clase en los próximos años.

- **27 algoritmos en 4 simuladores:** planificación de procesos, particiones dinámicas y fijas, memoria virtual (reemplazo de páginas, TLB, paginación y segmentación) y planificación de disco.
- **Explica cada decisión:** en cada paso se ve el estado del sistema y el motivo de la elección, con el gráfico completo debajo (Gantt, mapa de memoria, tabla de marcos o recorrido del brazo).
- **Comparar y ejemplos para clase:** corre todos los algoritmos con los mismos datos y trae casos preparados para mostrar cuándo conviene cada uno.
- **678 tests con pytest.** Lo desarrollé con TDD, con escenarios calculados a mano o tomados de parciales antes de escribir cada test.
- **Funciona sin internet:** Python + Flask, con anime.js incluida en el proyecto.

## Inicio rápido

```bash
git clone https://github.com/Tiaguwu/planificador-so.git
cd planificador-so
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
pip install flask pytest
python -m simuladores
```

Abrí http://127.0.0.1:5000. Los detalles de instalación y de cada simulador están más abajo.

## Simuladores

| Simulador | Tema | Dirección |
|---|---|---|
| **schedsim** | Planificación de procesos (FCFS, Prioridad, RR, SPN, SRTN) y predicción de ráfagas por envejecimiento | `/planificacion/` |
| **memsim** | Memoria con particiones dinámicas o fijas (first, best, next y worst-fit) | `/memoria/` |
| **discosim** | Planificación de disco (FIFO, LIFO, SSTF, SCAN, C-SCAN, LOOK, C-LOOK, N-STEP-SCAN, F-SCAN, N-STEP-LOOK, F-LOOK) | `/disco/` |
| **vmsim** | Memoria virtual: reemplazo de páginas (Óptimo, FIFO, LRU, Reloj y Reloj mejorado; NRU y segunda oportunidad a partir de una foto de la tabla), traducción de direcciones con TLB, y paginación, segmentación y segmentación paginada con tablas dadas | `/memoria-virtual/` |

## Requisitos

- Python 3.10 o superior
- Flask, para las páginas web
- pytest, para correr los tests

Las animaciones usan [anime.js](https://animejs.com/) (licencia MIT), que viene incluida en `src/simuladores/static/vendor/`: no hace falta instalarla ni tener internet.

## Instalación

Desde la carpeta del proyecto:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
pip install flask pytest
```

- `pip install -e .` instala los paquetes en modo editable: los cambios en `src/` se ven sin reinstalar.
- Todo queda dentro de `.venv`, sin tocar el Python del sistema. No hace falta `sudo`.
- En cada terminal nueva hay que volver a activar el entorno con `source .venv/bin/activate`.

## Uso

```bash
python -m simuladores
```

Abrí http://127.0.0.1:5000 en el navegador: la portada tiene un enlace a cada simulador. Con `Ctrl+C` se detiene el servidor.

Si aparece `Command 'python' not found`, falta activar el entorno: `source .venv/bin/activate` (en Ubuntu, fuera del entorno, Python se llama `python3`). Las páginas siguen el modo claro u oscuro del sistema.

Las cuatro páginas siguen el mismo esquema:

- **Arriba**, el algoritmo y una línea con los datos; **Editar datos** abre el editor. Recalculan apenas cambiás algo.
- **Simulación** arranca en el paso 0 y avanza con **Siguiente** o las flechas ← →. A la izquierda se ve el estado (la CPU y las colas, la memoria, los marcos o el disco); a la derecha, qué pasa en ese paso y **por qué** el algoritmo decidió eso. Debajo va el gráfico completo (Gantt, mapa de memoria, tabla de marcos o recorrido del brazo), con el futuro atenuado; un clic en una columna lleva a ese paso.
- **Resultados** muestra los indicadores, y **Comparar** corre todos los algoritmos con los mismos datos.
- **Ejemplos** (en memoria, memoria virtual y disco): casos preparados para mostrar en clase cuándo conviene cada algoritmo.

schedsim y memsim también tienen el **programa de terminal** que pide la consigna.

---

## schedsim: planificación de procesos

Simula una tanda de procesos tick a tick, con ráfagas de CPU y de E/S. Tiene en cuenta los tiempos que usa el sistema operativo para:

- aceptar procesos (TIP);
- terminarlos (TFP);
- conmutar entre ellos (TCP).

### Programa de terminal

```bash
python -m schedsim tanda1.txt
```

Si no se indica el archivo, el programa lo pide. Después de leerlo, pide por teclado:

1. la política (a–e);
2. TIP, TFP y TCP (enteros ≥ 0);
3. el quantum (entero ≥ 1), solo si se eligió Round Robin.

Si un dato es inválido, lo vuelve a pedir. Si el archivo tiene errores, muestra la línea con el problema y termina con código 1.

### Formato del archivo

Un proceso por línea:

```
nombre, arribo, ráfagas de CPU, duración de CPU, duración de E/S, prioridad
```

Ejemplo (`tanda1.txt`):

```
A,0,2,3,2,1
B,1,1,4,0,50
C,2,1,1,0,10
```

- `A,0,2,3,2,1` llega en t = 0 y tiene 2 ráfagas de CPU de 3 con una E/S de 2 entre ellas (CPU 3, E/S 2, CPU 3). Su prioridad es 1.
- Siempre hay una E/S menos que ráfagas de CPU. Con una sola ráfaga, la duración de E/S no se usa y puede ser 0.
- La prioridad va de 1 a 100; el número mayor es la mayor prioridad.
- Se ignoran las líneas vacías y los espacios alrededor de las comas. Los nombres no pueden repetirse.

En la página, el editor permite además ráfagas de distinta duración.

### Salidas

Junto al archivo de entrada se generan:

- `tanda1_eventos.txt`, con los eventos y el tick en que ocurren:
  - arribo e incorporación al sistema;
  - despacho, fin de ráfaga, quantum agotado y desalojo;
  - fin de E/S y atención de la interrupción;
  - terminación.
- `tanda1_resultados.txt`, con los indicadores, que también se muestran por pantalla:
  - **por proceso:** tiempo de retorno (TRp), retorno normalizado (TRn) y tiempo en listo;
  - **de la tanda:** TRt y TMRt;
  - **de la CPU:** tiempo desocupada, usada por el SO y usada por los procesos, en ticks y en porcentaje de TRt.

La página muestra además, en cada tick, la cola de listos en orden (con el dato que usa la política: prioridad, ráfaga o lo que falta), los bloqueados y el porqué de cada elección, junto con el diagrama de Gantt.

### Predecir ráfagas (envejecimiento)

SPN y SRTN necesitan la duración de la próxima ráfaga, que el SO no conoce: la estima con las anteriores. La pestaña **Predecir ráfagas** toma las ráfagas medidas, el peso `a` (entre 0 y 1) y la estimación inicial, y calcula cada estimación con

```
estimación = a × medida + (1 − a) × estimación anterior
```

mostrando la cuenta de cada paso y cuánto pesa cada medida en la última estimación (con a = 1/2, cada medida pesa la mitad que la siguiente: las viejas "envejecen").

### Criterios de la simulación

**Fijados por la consigna:**

- **Orden de los eventos de un mismo tick:**
  1. Corriendo → Terminado
  2. Corriendo → Bloqueado
  3. Corriendo → Listo
  4. Bloqueado → Listo
  5. Nuevo → Listo
  6. por último, el despacho
- **TCP:** todo despacho paga un TCP, incluido el primero. En Round Robin, si un único proceso agota su quantum, pasa a listo y vuelve a despacharse con un TCP.
- **Bloqueado → Listo** es instantáneo.
- **Round Robin:** que otro proceso vuelva de E/S no corta el quantum del que corre.
- **Prioridad externa y SRTN** son apropiativas, y el desalojado conserva lo que le falta de la ráfaga.
- **Tiempo en listo:** un proceso no cuenta tiempo en listo hasta cumplir su TIP.
- **Retornos:**
  - TRp va del arribo al final de su TFP.
  - TRn = TRp / tiempo de CPU.
  - TRt va del primer arribo al final del último TFP.

**Decisiones del proyecto:**

- **TIP:** cuando llega un proceso, el SO interrumpe al que corre para hacer el TIP. Si después nadie lo desaloja, el interrumpido sigue sin pagar TCP. *Pendiente de confirmar con la cátedra.*
- **Arribos simultáneos:** cada proceso paga su TIP, en el orden del archivo.
- **Tareas del SO** (TIP, TFP y TCP): se hacen de a una, en el orden en que se encolaron.
- **Apropiación:** la que provoca un proceso al entrar a listos se evalúa en el mismo tick.
- **TCP del propio despacho:** el proceso cuenta tiempo en listo mientras dura.
- **E/S:** dispositivos independientes, así que cada proceso bloqueado empieza su E/S enseguida.
- **SPN y SRTN:** SPN elige por la próxima ráfaga de CPU; SRTN, por lo que le falta a la ráfaga actual.
- **Desempates:**
  - en Prioridad, gana el que llegó antes a listos;
  - en SPN y SRTN, gana el de mayor prioridad y, si empatan, el que llegó antes;
  - en FCFS y Round Robin, manda el orden de la cola.

---

## memsim: particiones dinámicas y fijas

Simula la asignación contigua de memoria para un sistema multiprogramado y monoprocesador, tick a tick, con particiones dinámicas o fijas (se elige arriba, en **Particiones**). El ciclo de cada trabajo es:

1. arriba;
2. espera en la cola si no hay lugar;
3. el SO **selecciona** una partición;
4. el SO la **carga**;
5. el trabajo permanece en memoria su duración;
6. el SO **libera** la partición.

### Programa de terminal

```bash
python -m memsim tanda.txt
```

Después de leer el archivo, pide en este orden:

1. el tamaño de la memoria para usuarios, que tiene que alcanzar para el trabajo más grande;
2. la estrategia (a first-fit, b best-fit, c next-fit, d worst-fit);
3. los tiempos de selección, carga y liberación (enteros ≥ 0).

### Formato del archivo

Un trabajo por línea: `nombre, arribo, duración, memoria`. La duración es el tiempo que el trabajo permanece en memoria.

```
A,0,3,60
B,1,2,50
C,2,4,30
```

### Salidas

- `tanda_eventos.txt` tiene cada evento con su tiempo (selección, carga, fin y liberación). Debajo de cada cambio va la tabla de particiones: id, dirección de comienzo, tamaño y estado.
- `tanda_resultados.txt`, también por pantalla, tiene:
  - el tiempo de retorno de cada trabajo;
  - de la tanda, el tiempo de retorno, el tiempo medio de retorno y el índice de fragmentación externa.

La página muestra además, en cada tick, la memoria como una barra (particiones, huecos y lo que le falta a cada trabajo), la cola de espera, por qué la estrategia eligió ese hueco y por qué espera el primero de la cola (fragmentación externa, memoria llena, orden FIFO). Debajo va el mapa de la memoria en el tiempo, y Comparar marca la mejor estrategia.

### Ejemplos

El selector **Ejemplos** carga cuatro tandas de características distintas, como pide la consigna. En cada una gana una estrategia y la página explica por qué. Gana la de menor TMRt; si empatan, la de menor fragmentación.

| Tanda | Característica | Gana |
|---|---|---|
| 1 | trabajos que llenan justo el hueco del principio | First-fit |
| 2 | un hueco justo para cada trabajo | Best-fit |
| 3 | dos huecos iguales: importa cuál se elige | Next-fit |
| 4 | un trabajo grande que necesita la memoria sin cortes | Worst-fit |

Las tandas usan los tiempos del SO en 0, como en los ejercicios de la materia, y la página arranca así. Si se cargan tiempos mayores que 0, la barra y el mapa muestran rayada la parte de cada partición que el SO está cargando o liberando.

### Particiones fijas

Con **Particiones: fijas**, en lugar del tamaño de la memoria se escriben las particiones, una por renglón: `tamaño, dirección de comienzo` (sin dirección, va seguida de la anterior). La página trae las del ejercicio 7 del TP 4:

```
30, 40
40, 70
60, 110
30, 170
```

- La partición no se parte al asignar ni se une con sus vecinas al liberar; las cuatro estrategias eligen entre las particiones libres donde entra el trabajo.
- La memoria que no es de ninguna partición (en el ejemplo, de 0 a 40, la del SO) se muestra rayada.
- En la barra y en el mapa, cada partición ocupada muestra lo que usa el trabajo en su color y lo que sobra en un tono claro: es la **fragmentación interna**.
- Resultados muestra la fragmentación externa, la interna y la total; Comparar elige la mejor por TMRt y, si empatan, por la fragmentación total.

### Criterios de la simulación

- **Tabla de particiones:**
  - empieza con una sola partición libre;
  - el trabajo ocupa el principio del hueco elegido y el resto queda libre;
  - al liberar, se unen las libres contiguas;
  - no hay compactación.
- **Cola de espera:** FIFO estricto. Si el primero no entra, los de atrás esperan.
- **Tareas del SO:** se hacen de a una. Los trabajos cargados avanzan todos a la vez.
- **Una asignación por unidad de tiempo:** aunque la selección dure 0, el SO asigna como máximo un trabajo por tick. Si llegan varios juntos y entran todos, entran de a uno: en el tick de llegada, en el siguiente, y así. Liberar no ocupa ese turno: el que estaba esperando puede entrar en el mismo tick en que otro libera.
- **Orden en un mismo tick:** primero las terminaciones y liberaciones, después los arribos y al final la selección.
- **Next-fit** sigue desde la última partición elegida y da la vuelta.
- **Best-fit y worst-fit:** si empatan, gana la menor dirección.
- **Retorno de un trabajo:** va desde su arribo hasta el final de su liberación.
- **Índice de fragmentación externa:** suma, tick a tick, de la memoria libre desde que entra a memoria el primer trabajo hasta que entra el último, como se vio en la materia (en la práctica todos llegan en el instante 0). "Entrar" es recibir la partición. En particiones fijas, la memoria libre son las particiones libres.
- **Índice de fragmentación interna** (particiones fijas): suma, tick a tick, de lo que cada trabajo no usa de su partición, durante todo el tiempo que la ocupa (un desperdicio de 10 durante 2 ticks suma 20). En el ejercicio 7 del TP 4 con first-fit: externa 460, interna 620, total 1080.

---

## vmsim: memoria virtual

Tiene tres modos, que se eligen arriba: **reemplazo de páginas** y **traducción de direcciones con TLB** simulan la memoria virtual de un proceso con una cantidad fija de marcos; **paginación y segmentación** sigue el camino de una dirección con tablas que da el usuario, como en los ejercicios de la práctica. Solo tiene interfaz web.

### Datos

- **Cadena de referencias:** las páginas separadas por comas, punto y coma o espacios; pueden ser números o letras (`A B Cw`; minúsculas y mayúsculas son la misma página). Una escritura se marca con `w`, por ejemplo `3w`.
- **Marcos:** de 1 a 20.
- **Algoritmo:** Óptimo, FIFO, LRU, Reloj o Reloj mejorado.

### Salidas

- **Los marcos**, uno por tarjeta, con el dato que usa el algoritmo para elegir la víctima: en FIFO cuándo entró cada página, en LRU cuándo se usó por última vez, en el Óptimo cuándo se vuelve a usar y, en los relojes, los bits R y M y el puntero. En cada fallo con reemplazo, **por qué salió esa víctima**.
- **La tabla de la práctica:** una columna por referencia y una fila por marco, con la página que entra resaltada, F en cada fallo y la víctima debajo (↓ si se escribe en disco). En los relojes, * = R en 1, m = M en 1 y ▸ = puntero.
- **Resultados:** fallos de página, reemplazos, tasa de fallos y escrituras a disco.
- **Comparar:** los cinco algoritmos y una **curva de fallos según la cantidad de marcos**, que avisa si aparece la anomalía de Belady.
- **Elegir víctima:** sin cadena de referencias, a partir de una foto de la tabla en el momento del fallo (como el ejercicio 2 del TP 5): un renglón por página con `página, cargada, última referencia, R, M`. Dice qué página sale con **NRU** (la clase R-M más baja: 0-0, 0-1, 1-0, 1-1; si empatan, la más vieja), FIFO, LRU y **segunda oportunidad** (en orden de carga, salteando y borrando las de R = 1), con el porqué de cada una.

### Ejemplos

El selector **Ejemplos para clase** carga una cadena en la que gana cada algoritmo real (el de menos fallos; el Óptimo no compite, es la vara) y explica por qué:

| Ejemplo | Gana | La idea |
|---|---|---|
| Rachas que no vuelven | FIFO | la que entró primero es la que menos se necesita |
| Localidad | LRU | conserva las páginas que se usan una y otra vez |
| La aproximación ayuda | Reloj | el bit R le da otra oportunidad a la página que se vuelve a pedir |
| Páginas escritas | Reloj mejorado | prefiere sacar páginas limpias: menos fallos y ninguna escritura a disco |
| Anomalía de Belady | — | FIFO hace 9 fallos con 3 marcos y 10 con 4 |
| Cadena de la clase | — | la de la teoría (diapositiva 48): FIFO con 3 marcos hace 15 fallos; es la que trae la página por defecto |

### Traducción de direcciones con TLB

- **Datos:** direcciones lógicas (en decimal, `0x` hexa o `0b` binario; `w` al final si es escritura), tamaño de página, marcos y algoritmo de reemplazo, entradas de la TLB y su reemplazo (FIFO o LRU), y los tiempos de TLB, memoria y fallo de página.
- **Paginación por demanda:** la memoria arranca vacía; las páginas de las direcciones forman una cadena de referencias que decide el algoritmo de reemplazo elegido.
- **Cada acceso, paso a paso:** el camino de la dirección: sus bits partidos en página y desplazamiento, la TLB (acierto o fallo), la memoria (si la página está o hay fallo de página) y la dirección física (el desplazamiento pasa igual), con el tiempo y qué entró o salió de la TLB y de la memoria.
- **Costo de cada acceso** (primero se consulta la TLB): acierto = t TLB + t memoria; fallo de TLB = t TLB + 2 × t memoria; fallo de página = además, el tiempo de fallo.
- **Invalidación:** si una página sale de memoria, su entrada en la TLB se borra.
- **¿Qué tasa de aciertos hace falta?** La cuenta al revés: dado un objetivo de TAE (o de sobrecarga, solo traducir), despeja la tasa de aciertos mínima de la TLB (ejercicio 13 del TP 5: 1 ns, 5 ns y objetivo 2 ns → 0,8).
- **TAE, con las cuentas escritas:** el de la teoría de la materia, (1 − p) × t mem + p × t fallo, con p = tasa de fallos de página; el de la TLB, h × (t TLB + t mem) + (1 − h) × (t TLB + 2 × t mem), con h = tasa de aciertos; y el simulado, el promedio de lo que costó cada acceso, que junta las dos cosas.
- **Ejemplos:** localidad (la TLB acierta casi siempre), un ciclo más grande que la TLB (no acierta nunca) e invalidación.

### Paginación y segmentación (tablas dadas)

Sin memoria virtual ni TLB: las tablas ya están dadas y se sigue el camino de cada dirección, como en los ejercicios de la práctica. Hay tres casos:

| Caso | Datos | Cómo se llega a la física |
|---|---|---|
| **Paginación** | bits de la dirección lógica, tamaño de página y la tabla de páginas (`5, 2, 7, -`: el marco de cada página; `-` = no está en memoria; o pares `página:marco`) | la página se busca en la tabla y el marco se **yuxtapone** con el desplazamiento |
| **Segmentación** | la tabla de segmentos, un renglón por segmento con base y límite (`1400, 1000`, o `s: base, límite` con el número de segmento; el límite es opcional); direcciones como `(segmento, desplazamiento)` o, si se dan los bits de la dirección y del desplazamiento, como un número que se parte en segmento y desplazamiento | si el desplazamiento es menor que el límite, física = **base + desplazamiento**; si no, error de direccionamiento |
| **Segmentación paginada** | bits de segmento, página y offset; dónde empieza la tabla de segmentos y cuánto ocupa cada entrada de las dos tablas; un renglón por segmento cargado: `10 \| 4000 \| 6:14` (segmento, dónde empieza su tabla de páginas, página:marco) | la entrada del segmento está en base + s × tamaño de entrada y dice dónde está su tabla de páginas; la de la página, en esa base + p × tamaño de entrada, y dice el marco; el marco se yuxtapone con el offset |

- **Direcciones:** en decimal, `0x` hexa o `0b` binario. Si se dieron los bits de la dirección, una tira de 0 y 1 con esa cantidad de cifras se lee en binario (`1010110000111010`).
- **El recorrido, paso a paso:** la dirección partida en cajas (cada parte encima de la tabla que la usa), las tablas como columnas de memoria con la entrada consultada y su cuenta, la yuxtaposición o la suma, y la memoria física con el dato. Las flechas se dibujan de a una con **Siguiente**; si la traducción se corta (segmento inexistente o no cargado, fuera del límite, página no presente), se ve dónde y por qué, y se sigue con la próxima dirección.
- **Cálculos del programa** (paginación y segmentación paginada): cantidad mínima y máxima de segmentos y de páginas, tamaño de página y tamaño máximo de un programa, con la cuenta en potencias de 2, en palabras y en bytes (con el dato "bytes por palabra"). En paginación, si se da el tamaño de la memoria física (por ejemplo `2^32`), también la cantidad de marcos y los bits del marco y de la dirección física (ejercicio 12 del TP 4).
- **Ejemplos:** paginación en hexa (el desplazamiento pasa igual: `0x1ABC` → `0x7ABC`), la tabla de segmentos de Silberschatz con el borde del límite, segmentación con direcciones en binario (ejercicio 14 del TP 4) y un ejercicio de la práctica de segmentación paginada (`1010110000111010` con 4 | 3 | 9 bits y entradas de 3 y 2 palabras → 7226).

### Criterios de la simulación

- **Fallos:** los fallos con marcos vacíos cuentan como fallos; aparte se cuentan los reemplazos.
- **Marcos:** se llenan en orden y la página nueva ocupa el marco de la víctima, así cada fila de la tabla es siempre el mismo marco.
- **NRU (Elegir víctima):** el desempate dentro de la clase es la página más vieja, como se vio en clase.
- **Óptimo:** sale la que se vuelve a usar más tarde; si varias no se usan más, la que se cargó primero.
- **Reloj:** cargar o usar una página pone R = 1. En un fallo, el puntero busca la primera con R = 0 y pone en 0 las que saltea. Después de cargar, el puntero queda en el marco siguiente; en un acierto no se mueve. *Pendiente de confirmar con la cátedra.*
- **Reloj mejorado:** primera vuelta, busca R = 0 y M = 0 sin tocar bits; segunda vuelta, busca R = 0 y M = 1 poniendo R en 0; si no encontró, repite. *Pendiente de confirmar con la cátedra.*
- **Escrituras:** una página queda modificada desde que se escribe hasta que sale; al expulsarla se escribe en disco.

---

## discosim: planificación de disco

Simula el orden en que se atienden las peticiones a un disco y calcula el tiempo de acceso. Todas las peticiones están en la cola desde el principio y el dispositivo está siempre listo. Solo tiene interfaz web.

### Datos

- **Cadenas:** hasta dos (A y B), de al menos 15 peticiones cada una, escritas como pistas separadas por comas. Se simula la elegida.
- **Parámetros del disco:**
  - STM: seek time medio, en ms;
  - VR: velocidad de rotación, en rpm;
  - TT1S: transferencia de un sector, en ms;
  - TB: tamaño de bloque, en sectores;
  - TP: total de pistas, de 0 a TP;
  - PC: posición de las cabezas;
  - SC: sentido.
- **N y k:** N es el largo de cada sublista en N-STEP-SCAN y N-STEP-LOOK; k es la cantidad de peticiones de la primera lista en F-SCAN y F-LOOK.

Las cadenas y los parámetros se recuerdan en el navegador y se pueden guardar y cargar como archivo JSON.

### Salidas

- **Simulación**, por pasos: una regla con las pistas, el brazo que se mueve, las peticiones pendientes (con su distancia al brazo) y las atendidas, y **por qué va a esa pista** (distancias en SSTF, sentido del barrido, sublistas que esperan, ida al extremo o salto). Debajo, el gráfico del recorrido del brazo.
- **Tiempos:** rr = 30.000 / VR, tt1B = TT1S × TB y taT = st + rr + tt, con la cuenta, cuántos STM y rr se consideraron y el orden de atención con la distancia de cada movimiento y la total (dt).
- **Comparar:** los once algoritmos con los mismos datos.

### Modelos de seek

- **Consigna:** un STM por cada petición que obliga a mover el brazo. Con este modelo la distancia no cambia el taT, y varios algoritmos suelen empatar.
- **Proporcional al STM:** st = dt × (3 × STM / TP). Un seek medio equivale a recorrer un tercio del disco, así que gana el que mueve menos el brazo.
- **Proporcional al recorrido completo:** st = dt × (t recorrido / TP), con t recorrido = lo que tarda el brazo en ir de la pista 0 a la TP.

El modelo se elige en los parámetros; los tres muestran la cuenta en Tiempos.

### Ejemplos

El selector **Ejemplos** carga una cadena por estrategia, con seek proporcional:

| Ejemplo | Gana |
|---|---|
| La cadena ya viene en el orden óptimo | FIFO |
| La misma, al revés | LIFO |
| Grupos de peticiones cerca de la cabeza | SSTF |
| Un grupo cercano contra el sentido tienta a SSTF | LOOK |
| Todas adelante y la última en el extremo | Empatan los barridos: SCAN, C-SCAN, C-LOOK, N-STEP y F (con SCAN o con LOOK) |

SCAN, C-SCAN y C-LOOK no pueden recorrer menos que LOOK, porque la ida al extremo y el salto de retorno suman distancia. N-STEP-SCAN y F-SCAN atienden cada sublista con SCAN; N-STEP-LOOK y F-LOOK, con LOOK. Su ventaja no es la distancia sino la equidad: ninguna petición espera más de un barrido.

### Criterios de la simulación

- **Pistas:** van de 0 a TP. *Pendiente de confirmar con la cátedra.*
- **Sentido:** se da como dato (SC), interpretando las peticiones del ejercicio; si PC = 0 es creciente y si PC = TP, decreciente. FIFO y LIFO no lo usan.
- **SCAN y LOOK:** SCAN llega al extremo antes de volver, salvo que no queden peticiones del otro lado; LOOK vuelve en la última petición.
- **C-SCAN y C-LOOK:** C-SCAN salta al extremo opuesto; C-LOOK, a la petición más lejana del otro lado. El salto suma distancia.
- **SSTF:** a igual distancia, gana la petición que está en el sentido actual.
- **N-STEP y F (SCAN y LOOK):**
  - N-STEP arma sublistas de N peticiones en el orden de la cadena;
  - F-SCAN pone las primeras k peticiones en la primera lista y el resto en la segunda;
  - cada sublista se atiende con SCAN (N-STEP-SCAN, F-SCAN) o con LOOK (N-STEP-LOOK, F-LOOK).
- **Misma pista:** las peticiones a la misma pista se atienden seguidas, sin movimiento.
- **Tiempos con el modelo de la consigna:** *pendientes de confirmar con la cátedra.*

---

## Estructura del proyecto

```
src/
  simuladores/    Servidor común y portada (python -m simuladores)
  schedsim/       Planificación de procesos
      process.py, eventos.py, planificador.py, motor.py, envejecimiento.py
      cargador.py, metricas.py, salidas.py, programa.py
      web.py, servidor.py, static/
  memsim/         Particiones dinámicas y fijas
      particiones.py, fijas.py, estrategias.py, trabajo.py, motor.py
      cargador.py, metricas.py, salidas.py, programa.py
      ejemplos.py, web.py, servidor.py, static/
  vmsim/          Memoria virtual
      modelo.py, algoritmos.py, foto.py, direcciones.py, tlb.py, accesos.py
      tablas.py, segpag.py, calculos.py (paginación y segmentación con tablas dadas)
      ejemplos.py, web.py, web_tablas.py, servidor.py, static/
  discosim/       Planificación de disco
      modelo.py, algoritmos.py, tiempos.py
      ejemplos.py, web.py, servidor.py, static/
tests/            Tests con pytest (test_mem_*, test_vm_* y test_disco_* para memsim, vmsim y discosim)
```

En cada simulador, `web.py` devuelve los resultados en JSON y `servidor.py` es un Blueprint de Flask que el servidor común monta en su dirección.

## Tests

```bash
pytest -v
```

El proyecto se desarrolló con TDD. Los escenarios se calcularon a mano, o con ejercicios de parcial, antes de escribir cada test. Los ejemplos de memoria y de disco también tienen tests: si un cambio en un algoritmo hace que un ejemplo deje de ganar, el test avisa.

## Pendiente de confirmar con la cátedra

- **schedsim:** si la llegada de un proceso interrumpe al que corre para hacer el TIP.
- **memsim:** el formato JSON común.
- **vmsim:** los detalles del Reloj y del Reloj mejorado (por ejemplo, si el puntero avanza al cargar en un marco vacío y si, al buscar la víctima, se ponen en 0 los bits R de las páginas que se saltean) y si los fallos con marcos vacíos cuentan como fallos.
- **discosim:**
  - si las pistas van de 0 a TP;
  - el modelo de tiempo de la consigna, en el que la distancia no influye en el taT;
  - qué significa "la mejor estrategia" cuando empatan.

## Autor

Desarrollado por Tiago Martín Caranchi ([@Tiaguwu](https://github.com/Tiaguwu)) para la materia Sistemas Operativos de la UNTDF.
