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
