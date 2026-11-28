import pytest
from schedsim.cargador import leer_procesos
from schedsim.process import Rafaga, TipoRafaga

def test_una_linea_valida():
    [p] = leer_procesos(["P1,0,3,4,2,5"])

    assert p.pid == 1
    assert p.nombre == "P1"
    assert p.tiempo_llegada == 0
    assert p.prioridad == 5


def test_las_rafagas_se_expanden():
    [p] = leer_procesos(["P1,0,3,4,2,5"])

    assert p.rafagas == (
        Rafaga(TipoRafaga.CPU, 4),
        Rafaga(TipoRafaga.IO, 2),
        Rafaga(TipoRafaga.CPU, 4),
        Rafaga(TipoRafaga.IO, 2),
        Rafaga(TipoRafaga.CPU, 4),
    )


def test_con_una_sola_rafaga_no_se_usa_la_es():
    [p] = leer_procesos(["P1,0,1,4,0,5"])

    assert p.rafagas == (Rafaga(TipoRafaga.CPU, 4),)


def test_varias_lineas_reciben_pid_en_orden():
    procesos = leer_procesos(["A,0,1,1,0,1", "B,2,1,1,0,1", "C,3,1,1,0,1"])

    assert [p.pid for p in procesos] == [1, 2, 3]


def test_ignora_lineas_vacias_y_espacios():
    procesos = leer_procesos(["A,0,1,1,0,1", "", " B , 2 , 1 , 1 , 0 , 1 "])

    assert len(procesos) == 2
    assert procesos[1].nombre == "B"
    assert procesos[1].pid == 2


@pytest.mark.parametrize(
    "linea",
    [
        pytest.param("A,0,1,1,1", id="campos-de-menos"),
        pytest.param("A,0,1,1,0,1,9", id="campos-de-mas"),
        pytest.param("A,x,1,1,0,1", id="no-es-numero"),
        pytest.param("A,0,0,1,0,1", id="cantidad-cero"),
        pytest.param("A,0,1,0,0,1", id="cpu-cero"),
        pytest.param("A,0,2,1,0,1", id="es-cero-con-varias-refagas"),
        pytest.param("A,0,1,1,0,101", id="prioridad-fuera-de-rango"),
    ],
)
def test_linea_invalidad_se_rechaza_con_su_numero(linea):
    with pytest.raises(ValueError, match="línea 2"):
        leer_procesos(["OK,0,1,1,0,1", linea])


def test_nombre_repetido_se_rechada():
    with pytest.raises(ValueError, match="línea 2"):
        leer_procesos(["A,0,1,1,0,1", "A,3,1,1,0,1"])