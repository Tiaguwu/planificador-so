"""Cadenas de ejemplo para clase (VM-14): una en la que gana cada algoritmo real y la anomalía de Belady.

Gana el de menos fallos entre FIFO, LRU, Reloj y Reloj mejorado; el Óptimo no compite (es la vara).
"""

EJEMPLOS = [
    {
        "nombre": "FIFO gana",
        "datos": {"referencias": "6, 5, 1, 1, 4, 4, 5, 2, 1, 1, 3, 4, 2, 5, 3", "marcos": 3, "algoritmo": "FIFO"},
        "ganadores": {"FIFO"},
        "conclusion": (
            "Cada página se usa en una racha y después tarda en volver: la que entró primero es justo la que "
            "menos se necesita, así que FIFO hace 7 fallos, igual que el Óptimo. LRU y los relojes se guían por "
            "el uso reciente: en la referencia 8 (página 2) sacan la 1, que se vuelve a pedir enseguida, y "
            "terminan con 11."
        ),
    },
    {
        "nombre": "LRU gana",
        "datos": {"referencias": "3, 4, 3, 1, 2, 3, 1, 4, 3, 1, 2, 3", "marcos": 3, "algoritmo": "LRU"},
        "ganadores": {"LRU"},
        "conclusion": (
            "Localidad: la 3 y la 1 se usan una y otra vez, y la 4 y la 2 aparecen cada tanto. LRU conserva las "
            "que se usaron hace poco y hace 6 fallos, igual que el Óptimo. FIFO y los relojes sacan la 3 en la "
            "referencia 5 porque fue la primera en entrar (en los relojes todas tienen R = 1 y la vuelta completa "
            "los vuelve FIFO), aunque es la más usada: 9 fallos."
        ),
    },
    {
        "nombre": "Reloj gana",
        "datos": {"referencias": "3, 2, 2, 1, 5, 2, 6, 3, 5, 1, 5, 1", "marcos": 3, "algoritmo": "RELOJ"},
        "ganadores": {"RELOJ"},
        "conclusion": (
            "El Reloj aproxima LRU con un solo bit, y acá la aproximación le juega a favor. En la referencia 8 "
            "(página 3) el puntero encuentra la 5 con R = 1 (se cargó en la referencia 5), le da otra oportunidad y saca la 2, "
            "que ya no vuelve. LRU saca la 5 porque se usó un poco antes, y la 5 se vuelve a pedir enseguida. "
            "Reloj: 7 fallos; los demás, 8. El Reloj mejorado, sin escrituras, no apaga los R en la primera "
            "vuelta y termina eligiendo como LRU."
        ),
    },
    {
        "nombre": "Reloj mejorado gana",
        "datos": {"referencias": "3w, 4, 4, 4, 1, 5w, 3w, 2, 4, 5, 5, 3", "marcos": 3, "algoritmo": "RELOJ_MEJORADO"},
        "ganadores": {"RELOJ_MEJORADO"},
        "conclusion": (
            "La 3 y la 5 se escriben. FIFO, LRU y el Reloj las expulsan, tienen que escribirlas en disco 3 veces "
            "y después las vuelven a necesitar: 9 fallos. El Reloj mejorado prefiere sacar páginas limpias (4, 1 "
            "y 2), deja las modificadas en memoria y hace 6 fallos, como el Óptimo, sin ninguna escritura a "
            "disco. En escrituras le gana incluso al Óptimo, que solo mira los fallos."
        ),
    },
    {
        "nombre": "Anomalía de Belady",
        "datos": {"referencias": "1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5", "marcos": 4, "algoritmo": "FIFO"},
        "belady": {"algoritmo": "FIFO", "marcos": 4},
        "conclusion": (
            "Con FIFO, esta cadena hace 9 fallos con 3 marcos y 10 con 4: más memoria, más fallos. Mirá la curva "
            "de la comparación: a los relojes les pasa lo mismo. LRU y el Óptimo nunca la sufren porque son "
            "algoritmos de pila: lo que está en memoria con N marcos también está con N + 1."
        ),
    },
]


EJEMPLOS.append({
    "nombre": "Cadena de la clase (diapositiva 48)",
    "datos": {"referencias": "7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 0, 3, 2, 1, 2, 7, 0, 1", "marcos": 3, "algoritmo": "FIFO"},
    "clase": {"algoritmo": "FIFO", "fallos": 15},
    "conclusion": (
        "La secuencia de referencia de la teoría (clase 4.2): con 3 marcos, FIFO hace 15 fallos de página, como "
        "en la diapositiva 48. Cambiá el algoritmo para comparar: el Óptimo hace 9, LRU 13 y los relojes 14."
    ),
})


# ---------- Etapa 2: traducción de direcciones con TLB ----------

_TIEMPOS = {"tamanio_pagina": 1024, "t_tlb": 20, "t_mem": 100, "t_fallo": 1000}

EJEMPLOS_TRADUCCION = [
    {
        "nombre": "Localidad: la TLB acierta casi siempre",
        "datos": {**_TIEMPOS, "direcciones": "100, 104, 108, 1124, 1128, 112, 116, 1132, 120, 1136",
                  "marcos": 3, "algoritmo": "LRU", "entradas_tlb": 2, "reemplazo_tlb": "LRU"},
        "tasa_minima": 0.8,
        "conclusion": (
            "El programa recorre datos que están cerca (dos páginas, la 0 y la 1). Solo fallan en la TLB los "
            "dos primeros accesos a cada página; después la traducción ya está y cada acceso cuesta "
            "t_TLB + t_mem. Con 8 aciertos de 10, el TAE de la fórmula queda en 140 ns, cerca de los 100 ns "
            "de un acceso directo: por eso una TLB chica alcanza."
        ),
    },
    {
        "nombre": "Ciclo más grande que la TLB: falla siempre",
        "datos": {**_TIEMPOS, "direcciones": "0, 1024, 2048, 4, 1028, 2052, 8, 1032, 2056",
                  "marcos": 3, "algoritmo": "LRU", "entradas_tlb": 2, "reemplazo_tlb": "LRU"},
        "tasa_maxima": 0.0,
        "conclusion": (
            "Se recorren tres páginas en ciclo (0, 1, 2, 0, 1, 2…) con una TLB de 2 entradas y LRU: justo antes "
            "de volver a necesitar una página, LRU la saca porque es la usada hace más tiempo. La TLB no acierta "
            "nunca, aunque las tres páginas están en memoria (solo 3 fallos de página). Probá con 3 entradas: "
            "acierta todo lo demás."
        ),
    },
    {
        "nombre": "Invalidación: la página sale de memoria",
        "datos": {**_TIEMPOS, "direcciones": "3500, 3600, 100, 3700, 2100, 50",
                  "marcos": 2, "algoritmo": "FIFO", "entradas_tlb": 1, "reemplazo_tlb": "FIFO"},
        "invalida_en": 5,
        "conclusion": (
            "En el acceso 5 FIFO saca la página 3 del marco 0 para cargar la 2. La TLB tenía 3 → marco 0: si no "
            "se borrara, un pedido a la página 3 iría al marco 0 y leería los datos de la 2. Por eso, cuando una "
            "página sale de memoria, su entrada en la TLB se invalida. Fijate también en la diferencia entre el "
            "TAE simulado y el de la fórmula: la fórmula no cuenta los fallos de página."
        ),
    },
]
