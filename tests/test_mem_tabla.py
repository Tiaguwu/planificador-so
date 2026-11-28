import pytest

from memsim.particiones import Particion, TablaParticiones


def test_tabla_nueva_tiene_una_particion_libre():
    tabla = TablaParticiones(100)

    assert tabla.particiones == (Particion(1, 0, 100),)
    assert tabla.particiones[0].libre


def test_asignar_divide_el_hueco():
    tabla = TablaParticiones(100)

    tabla.asignar(1, "A", 30)

    assert tabla.particiones == (
        Particion(1, 0, 30, "A"),
        Particion(2, 30, 70),
    )


def test_asignar_un_hueco_exacto_no_crea_particion_vacia():
    tabla = TablaParticiones(100)

    tabla.asignar(1, "A", 100)

    assert tabla.particiones == (Particion(1, 0, 100, "A"),)


def test_liberar_sin_vecinas_libres():
    tabla = TablaParticiones(100)
    tabla.asignar(1, "A", 30)
    tabla.asignar(2, "B", 30)
    tabla.asignar(3, "C", 40)

    tabla.liberar("B")

    assert tabla.particiones == (
        Particion(1, 0, 30, "A"),
        Particion(2, 30, 30),
        Particion(3, 60, 40, "C"),
    )


def test_liberar_une_con_la_derecha():
    tabla = TablaParticiones(100)
    tabla.asignar(1, "A", 30)

    tabla.liberar("A")

    assert tabla.particiones == (Particion(1, 0, 100),)


def test_liberar_une_con_la_izquierda():
    tabla = TablaParticiones(100)
    tabla.asignar(1, "A", 30)
    tabla.asignar(2, "B", 70)
    tabla.liberar("A")

    tabla.liberar("B")

    assert tabla.particiones == (Particion(1, 0, 100),)


def test_liberar_une_con_ambos_lados_y_conserva_el_id_de_la_izquierda():
    tabla = TablaParticiones(100)
    tabla.asignar(1, "A", 20)
    tabla.asignar(2, "B", 30)
    tabla.asignar(3, "C", 50)
    tabla.liberar("A")
    tabla.liberar("C")

    tabla.liberar("B")

    assert tabla.particiones == (Particion(1, 0, 100),)


@pytest.mark.parametrize(
    "accion, se_menciona",
    [
        (lambda t: t.asignar(1, "B", 10), "ocupada"),
        (lambda t: t.asignar(2, "B", 80), "necesita"),
        (lambda t: t.asignar(9, "B", 10), "no existe"),
        (lambda t: t.liberar("Z"), "no tiene"),
    ],
)
def test_errores(accion, se_menciona):
    tabla = TablaParticiones(100)
    tabla.asignar(1, "A", 30)

    with pytest.raises(ValueError, match=se_menciona):
        accion(tabla)