import pytest

from memsim.cargador import leer_trabajos
from memsim.trabajo import Trabajo


def test_lee_trabajos_ignorando_vacias_y_espacios():
    trabajos = leer_trabajos(["A,0,3,60", "", "  B , 1 , 2 , 50  "])

    assert trabajos == [Trabajo("A", 0, 3, 60), Trabajo("B", 1, 2, 50)]


@pytest.mark.parametrize(
    "linea",
    [
        pytest.param("A,0,3", id="campos-de-menos"),
        pytest.param("A,0,3,60,1", id="campos-de-mas"),
        pytest.param("A,x,3,60", id="no-es-numero"),
        pytest.param("A,0,0,60", id="duracion-cero"),
        pytest.param("A,0,3,0", id="memoria-cero"),
        pytest.param("OK,0,3,60", id="nombre-repetido"),
    ],
)
def test_linea_invalida_se_rechaza_con_su_numero(linea):
    with pytest.raises(ValueError, match="línea 2"):
        leer_trabajos(["OK,0,1,10", linea])