"""N-STEP-LOOK, F-LOOK y seek por tiempo de recorrido completo (DI-26).

Escenario: TP 7, ejercicio 7. Cilindros 0 a 4000; el brazo terminó en 225 y antes estuvo
en 189, así que sube; peticiones 48, 987, 2605, 3005, 640, 693, 1028, 693, 2240.
Recorrer los 4000 cilindros lleva 40 ms; el seek es proporcional a eso (0,01 ms por pista).
N = 4 para N-STEP; en F-SCAN/F-LOOK las últimas 3 llegan mientras se atienden las primeras 6 (k = 6).
"""

import pytest

from discosim.algoritmos import flook, fscan, nstep_look, nstep_scan
from discosim.modelo import Peticion, Sentido, TipoPaso
from discosim.tiempos import calcular_tiempos
from discosim.web import comparar, simular
from simuladores.servidor import crear_app

PISTAS_TP = [48, 987, 2605, 3005, 640, 693, 1028, 693, 2240]
TP7 = [Peticion(i, pista) for i, pista in enumerate(PISTAS_TP, start=1)]
# 6000 rpm: una vuelta = 10 ms; 32 sectores por pista: un sector = 10/32 ms; un bloque = un sector
DISCO_TP7 = {"stm": 0, "vr": 6000, "tt1s": 10 / 32, "tb": 1}
DATOS_WEB = {"pistas": PISTAS_TP, "stm": 0, "vr": 6000, "tt1s": 0.3125, "tb": 1, "tp": 4000,
             "pc": 225, "sc": "C", "n": 4, "k": 6, "modelo": "recorrido", "t_recorrido": 40}


def pistas(sublistas):
    return [[p.pista for p in sublista] for sublista in sublistas]


# ---------- N-STEP-LOOK ----------

def test_nstep_look_del_tp():
    recorrido = nstep_look(TP7, 225, Sentido.CRECIENTE, 4)

    assert pistas(recorrido.sublistas) == [[48, 987, 2605, 3005], [640, 693, 1028, 693], [2240]]
    assert [p.pista for p in recorrido.orden] == [987, 2605, 3005, 48, 640, 693, 693, 1028, 2240]
    assert recorrido.distancia_total == 5737 + 980 + 1212        # 7929


def test_nstep_look_no_va_a_los_extremos():
    recorrido = nstep_look(TP7, 225, Sentido.CRECIENTE, 4)
    assert all(p.tipo == TipoPaso.ATENCION for p in recorrido.pasos)


def test_nstep_scan_del_mismo_tp_recorre_mas():
    # SCAN va hasta 4000 en la primera sublista y hasta 0 en la segunda
    recorrido = nstep_scan(TP7, 225, Sentido.CRECIENTE, 4000, 4)
    assert recorrido.distancia_total == 7727 + 1076 + 1212       # 10015


def test_nstep_look_cada_paso_sabe_su_sublista():
    recorrido = nstep_look(TP7, 225, Sentido.CRECIENTE, 4)
    assert [p.sublista for p in recorrido.pasos] == [1] * 4 + [2] * 4 + [3]


@pytest.mark.parametrize("n", [0, -1, 1.5, True])
def test_nstep_look_n_invalido(n):
    with pytest.raises(ValueError, match="n debe"):
        nstep_look(TP7, 225, Sentido.CRECIENTE, n)


# ---------- F-LOOK ----------

def test_flook_del_tp():
    recorrido = flook(TP7, 225, Sentido.CRECIENTE, 6)

    assert pistas(recorrido.sublistas) == [[48, 987, 2605, 3005, 640, 693], [1028, 693, 2240]]
    assert [p.pista for p in recorrido.orden] == [640, 693, 987, 2605, 3005, 48, 693, 1028, 2240]
    assert recorrido.distancia_total == 5737 + 2192              # 7929


def test_fscan_del_mismo_tp_recorre_mas():
    recorrido = fscan(TP7, 225, Sentido.CRECIENTE, 4000, 6)
    # sube hasta 4000 (3775), baja a 48 (3952); la segunda lista baja a 0 (48) y sube a 2240
    assert recorrido.distancia_total == 3775 + 3952 + 48 + 2240


@pytest.mark.parametrize("k", [0, 10])
def test_flook_k_invalido(k):
    with pytest.raises(ValueError, match="k debe"):
        flook(TP7, 225, Sentido.CRECIENTE, k)


# ---------- Seek por tiempo de recorrido completo ----------

def test_seek_por_recorrido_completo():
    tiempos = calcular_tiempos(nstep_look(TP7, 225, Sentido.CRECIENTE, 4), **DISCO_TP7,
                               modelo="recorrido", maximo=4000, t_recorrido=40)

    assert tiempos.seek_por_pista == pytest.approx(0.01)         # 40 ms / 4000 pistas
    assert tiempos.st_total == pytest.approx(79.29)
    assert tiempos.rr_total == pytest.approx(9 * 5)              # rr = 30000 / 6000
    assert tiempos.tt_total == pytest.approx(9 * 0.3125)
    assert tiempos.tat == pytest.approx(79.29 + 45 + 2.8125)


@pytest.mark.parametrize("extra, se_menciona", [
    ({}, "tiempo de recorrido"),
    ({"t_recorrido": 0}, "tiempo de recorrido"),
    ({"t_recorrido": 40, "maximo": None}, "total de pistas"),
])
def test_errores_del_seek_por_recorrido(extra, se_menciona):
    datos = {"modelo": "recorrido", "maximo": 4000, **extra}
    with pytest.raises(ValueError, match=se_menciona):
        calcular_tiempos(nstep_look(TP7, 225, Sentido.CRECIENTE, 4), **DISCO_TP7, **datos)


def test_los_otros_dos_modelos_siguen_igual():
    recorrido = nstep_look(TP7, 225, Sentido.CRECIENTE, 4)
    disco = {**DISCO_TP7, "stm": 30}
    # 9 peticiones pero 8 movimientos: la segunda 693 está en la misma pista que la primera
    assert calcular_tiempos(recorrido, **disco).st_total == pytest.approx(8 * 30)
    assert calcular_tiempos(recorrido, **disco, modelo="proporcional", maximo=4000).seek_por_pista == pytest.approx(3 * 30 / 4000)


# ---------- Web ----------

def test_web_simula_nstep_look_y_flook():
    r = simular({**DATOS_WEB, "algoritmo": "NSTEPLOOK"})
    assert r["algoritmo"] == "N-STEP-LOOK"
    assert r["distancia_total"] == 7929
    assert r["sublistas"] == [[1, 2, 3, 4], [5, 6, 7, 8], [9]]
    assert r["tiempos"]["modelo"] == "recorrido"
    assert r["tiempos"]["t_recorrido"] == 40
    assert r["tiempos"]["tat"] == pytest.approx(127.1025)

    r = simular({**DATOS_WEB, "algoritmo": "FLOOK"})
    assert r["algoritmo"] == "F-LOOK"
    assert r["sublistas"] == [[1, 2, 3, 4, 5, 6], [7, 8, 9]]


def test_web_compara_los_once():
    filas = comparar(DATOS_WEB)["comparacion"]
    nombres = [f["nombre"] for f in filas]
    assert len(filas) == 11
    assert "N-STEP-LOOK" in nombres and "F-LOOK" in nombres
    distancia = {f["algoritmo"]: f["distancia_total"] for f in filas}
    assert distancia["NSTEPLOOK"] == distancia["FLOOK"] == 7929
    assert distancia["NSTEP"] == 10015


@pytest.mark.parametrize("cambio, fragmento", [
    ({"algoritmo": "NSTEPLOOK", "n": 0}, "n debe"),
    ({"algoritmo": "FLOOK", "k": 20}, "k debe"),
    ({"algoritmo": "LOOK", "t_recorrido": None}, "t_recorrido"),
    ({"algoritmo": "LOOK", "t_recorrido": -5}, "t_recorrido"),
])
def test_web_errores(cambio, fragmento):
    r = simular({**DATOS_WEB, **cambio})
    assert fragmento in r["error"]


def test_web_sin_t_recorrido_alcanza_con_los_otros_modelos():
    datos = {k: v for k, v in DATOS_WEB.items() if k != "t_recorrido"}
    assert "error" not in simular({**datos, "algoritmo": "LOOK", "modelo": "proporcional"})


def test_servidor_simula_nstep_look():
    r = crear_app().test_client().post("/disco/api/simular", json={**DATOS_WEB, "algoritmo": "NSTEPLOOK"})
    assert r.status_code == 200 and r.get_json()["distancia_total"] == 7929
