import pytest

from schedsim.process import TipoRafaga, Proceso


RAFAGAS_VALIDAS = [(TipoRafaga.CPU, 4), (TipoRafaga.IO, 3), (TipoRafaga.CPU, 2)]


@pytest.fixture
def crear_proceso():
    """Devuelve una función que crea un proceso válido.
    Cada test cambia solo el dato que quiere romper."""

    def _crear(pid=1, tiempo_llegada=0, prioridad=1, rafagas=None, nombre=None):
        if rafagas is None:
            rafagas = list(RAFAGAS_VALIDAS)
        return Proceso(
            pid=pid,
            tiempo_llegada=tiempo_llegada,
            prioridad=prioridad,
            rafagas=rafagas,
            nombre=nombre,
        )
    return _crear