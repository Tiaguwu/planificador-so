"""Predicción de la próxima ráfaga de CPU por envejecimiento (promedio exponencial), W18.

estimación(n+1) = a × medida(n) + (1 − a) × estimación(n)
Sin estimación inicial se empieza por la primera medida (como Tanenbaum); con una inicial,
la primera estimación ya la mezcla con la primera medida.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Prediccion:
    medidas: tuple
    a: float
    inicial: float | None
    estimaciones: tuple        # la estimación después de cada medida
    pesos: tuple               # cuánto pesa cada medida en la predicción final
    peso_inicial: float        # cuánto pesa la estimación inicial (0 si no hay)

    @property
    def prediccion(self):
        return self.estimaciones[-1]


def predecir(medidas, a, inicial=None):
    medidas = tuple(medidas)
    if not medidas:
        raise ValueError("medidas: hace falta al menos una ráfaga medida")
    if any(m < 0 for m in medidas):
        raise ValueError("medidas: las ráfagas no pueden ser negativas")
    if not 0 <= a <= 1:
        raise ValueError("a: tiene que estar entre 0 y 1")
    n = len(medidas)
    estimaciones = []
    if inicial is None:
        estimacion = medidas[0]
        estimaciones.append(estimacion)
        resto = medidas[1:]
        pesos = [(1 - a) ** (n - 1)] + [a * (1 - a) ** (n - 1 - i) for i in range(1, n)]
        peso_inicial = 0.0
    else:
        estimacion = inicial
        resto = medidas
        pesos = [a * (1 - a) ** (n - 1 - i) for i in range(n)]
        peso_inicial = (1 - a) ** n
    for medida in resto:
        estimacion = a * medida + (1 - a) * estimacion
        estimaciones.append(estimacion)
    return Prediccion(medidas, a, inicial, tuple(estimaciones), tuple(pesos), peso_inicial)
