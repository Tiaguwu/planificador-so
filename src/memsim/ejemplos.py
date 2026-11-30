"""Cuatro tandas de características distintas: en cada una gana una estrategia (ME-27).

Gana la de menor tiempo medio de retorno (TMRt); a igual TMRt, la de menor fragmentación.
Los tiempos del SO van en 0, como en los ejercicios de la materia.
"""

_TIEMPOS = {"memoria": 100, "seleccion": 0, "carga": 0, "liberacion": 0}


def _datos(estrategia, trabajos):
    lista = [{"nombre": n, "arribo": a, "duracion": d, "memoria": m} for n, a, d, m in trabajos]
    return {**_TIEMPOS, "estrategia": estrategia, "trabajos": lista}


EJEMPLOS = [
    {
        "nombre": "First-fit gana",
        "caracteristica": "trabajos que llenan justo el hueco del principio",
        "datos": _datos("a", [("T1", 0, 6, 35), ("T2", 3, 9, 15), ("T3", 4, 7, 20),
                              ("T4", 6, 9, 20), ("T5", 6, 6, 15), ("T6", 6, 6, 30)]),
        "ganadora": "a",
        "conclusion": (
            "En el tick 6 llegan juntos T4 (20), T5 (15) y T6 (30), y hay dos huecos: 35 al principio "
            "y 30 al final. First-fit pone T4 y T5 al principio y lo llena justo (20 + 15 = 35); T6 entra "
            "exacto en el de 30. Best-fit y next-fit ponen T4 en el hueco de 30 y worst-fit pone ahí a T5: "
            "ese hueco se rompe y T6 tiene que esperar."
        ),
    },
    {
        "nombre": "Best-fit gana",
        "caracteristica": "un hueco justo para cada trabajo",
        "datos": _datos("b", [("T1", 0, 2, 60), ("T2", 0, 9, 30), ("T3", 1, 4, 15),
                              ("T4", 4, 8, 10), ("T5", 4, 8, 45), ("T6", 5, 4, 45)]),
        "ganadora": "b",
        "conclusion": (
            "En el tick 4 llegan T4 (10) y T5 (45), y hay dos huecos justos: 10 al final y 45 en el medio. "
            "Best-fit pone cada uno en su hueco exacto. Las demás ponen T4 en el hueco de 45, que queda "
            "en 35: hay 45 libres pero no contiguos (fragmentación externa) y T5 espera hasta que termina T2."
        ),
    },
    {
        "nombre": "Next-fit gana",
        "caracteristica": "dos huecos iguales: importa cuál se elige",
        "datos": _datos("c", [("T1", 0, 2, 45), ("T2", 0, 7, 10), ("T3", 1, 8, 25),
                              ("T4", 2, 9, 55), ("T5", 3, 8, 35), ("T6", 3, 6, 10)]),
        "ganadora": "c",
        "conclusion": (
            "Cuando T1 termina quedan dos huecos de 45, uno al principio y otro al final. Next-fit sigue "
            "desde donde dejó y pone T3 en el del final; así, cuando T2 termina, queda un bloque de 55 al "
            "principio justo para T4, y cuando T3 termina su hueco se une con el resto y entran T5 (35) y "
            "T6. Las demás ponen T3 al principio (best-fit y worst-fit desempatan por la menor dirección): "
            "T4 queda en el medio y los huecos que quedan (25 y 20) no alcanzan para T5."
        ),
    },
    {
        "nombre": "Worst-fit gana",
        "caracteristica": "un trabajo grande que necesita la memoria sin cortes",
        "datos": _datos("d", [("T1", 0, 9, 45), ("T2", 2, 10, 25), ("T3", 2, 3, 35),
                              ("T4", 2, 7, 10), ("T5", 4, 9, 60), ("T6", 5, 8, 15)]),
        "ganadora": "d",
        "conclusion": (
            "Las demás meten T4 (10) en el hueco exacto entre T3 y T2; cuando esos dos terminan, T4 "
            "queda en el medio, parte la memoria en 35 y 55 y T5 (60) no entra. Worst-fit lo pone en el "
            "hueco más grande, al final: al liberarse T3 y T2 se forma un hueco de 70 y T5 entra antes."
        ),
    },
]
