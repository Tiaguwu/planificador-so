from dataclasses import FrozenInstanceError

import pytest

from memsim.trabajo import Trabajo


def test_trabajo_guarda_sus_datos():
    t = Trabajo("A", 2, 5, 60)

    assert (t.nombre, t.arribo, t.duracion, t.memoria) == ("A", 2, 5, 60)


def test_trabajo_es_inmutable():
    t = Trabajo("A", 0, 5, 60)

    with pytest.raises(FrozenInstanceError):
        t.memoria = 10


@pytest.mark.parametrize(
    "datos, se_menciona",
    [
        (("", 0, 5, 60), "nombre"),
        (("A", -1, 5, 60), "arribo"),
        (("A", 0, 0, 60), "duracion"),
        (("A", 0, 5, 0), "memoria"),
        (("A", 0, 2.5, 60), "duracion"),
        (("A", 0, 5, True), "memoria"),
    ],
)
def test_datos_invalidos_se_rechazan(datos, se_menciona):
    with pytest.raises(ValueError, match=se_menciona):
        Trabajo(*datos)