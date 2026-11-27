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