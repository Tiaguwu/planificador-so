"""Cuatro tandas de características distintas: en cada una gana una estrategia (ME-27).

Gana la de menor tiempo medio de retorno (TMRt); a igual TMRt, la de menor fragmentación.
"""

_TIEMPOS = {"memoria": 100, "seleccion": 1, "carga": 1, "liberacion": 1}


def _datos(estrategia, trabajos):
    lista = [{"nombre": n, "arribo": a, "duracion": d, "memoria": m} for n, a, d, m in trabajos]
    return {**_TIEMPOS, "estrategia": estrategia, "trabajos": lista}


EJEMPLOS = [
    {
        "nombre": "First-fit gana",
        "caracteristica": "trabajos grandes y chicos mezclados",
        "datos": _datos("a", [("T1", 0, 3, 50), ("T2", 3, 4, 15), ("T3", 5, 8, 30),
                              ("T4", 5, 7, 15), ("T5", 6, 9, 55), ("T6", 7, 9, 50)]),
        "ganadora": "a",
        "conclusion": (
            "First-fit acomoda T3 y T4 al principio, uno al lado del otro, y deja libre la parte alta: "
            "cuando T2 termina se forma un hueco de 55 y T5 entra enseguida. Best-fit y next-fit mandan "
            "T3 arriba (dirección 65) y worst-fit manda ahí a T4: ese trabajo en la zona alta parte la "
            "memoria y T5 tiene que esperar."
        ),
    },
    {
        "nombre": "Best-fit gana",
        "caracteristica": "un hueco justo para cada trabajo chico",
        "datos": _datos("b", [("T1", 0, 2, 35), ("T2", 2, 10, 55), ("T3", 3, 4, 15),
                              ("T4", 3, 5, 10), ("T5", 4, 10, 20)]),
        "ganadora": "b",
        "conclusion": (
            "Best-fit pone T4 (10) en el hueco exacto del final y deja intacto el de 20 para T5. "
            "Las demás parten el hueco de 20 con T4: quedan dos huecos de 10, hay 20 libres pero no "
            "contiguos (fragmentación externa) y T5 espera."
        ),
    },
    {
        "nombre": "Next-fit gana",
        "caracteristica": "arribos espaciados, uno cada 3 ticks",
        "datos": _datos("c", [("T1", 0, 3, 40), ("T2", 3, 3, 20), ("T3", 6, 5, 35),
                              ("T4", 9, 10, 50), ("T5", 12, 9, 40), ("T6", 15, 8, 20)]),
        "ganadora": "c",
        "conclusion": (
            "Next-fit sigue desde donde dejó: pone T3 en la zona alta y los trabajos rotan por toda la "
            "memoria. Cuando T3 termina, su hueco se une con el libre de al lado y T5 (40) entra. "
            "Las otras tres ponen todo al principio (con huecos de 40 y 40, best-fit y worst-fit "
            "desempatan por la menor dirección): T4 queda en el medio y T5 no entra en ninguno de los "
            "huecos que quedan (35 y 15)."
        ),
    },
    {
        "nombre": "Worst-fit gana",
        "caracteristica": "ráfaga de trabajos medianos que llegan juntos",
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
