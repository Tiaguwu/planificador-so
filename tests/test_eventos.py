import pytest
from dataclasses import FrozenInstanceError
from schedsim.eventos import Evento, TipoEvento, Causa


def test_evento_guarda_sus_datos():
    e = Evento(tick=5, tipo=TipoEvento.TIEMPO_AGOTADO, pid=2, causa=Causa.QUANTUM)

    assert e.tick == 5
    assert e.tipo == TipoEvento.TIEMPO_AGOTADO
    assert e.pid == 2
    assert e.causa == Causa.QUANTUM


def test_causa_es_none_si_no_se_indica():
    e = Evento(tick=5, tipo=TipoEvento.ARRIBO, pid=2)

    assert e.causa is None


def test_evento_es_inmutable():
    e = Evento(tick=5, tipo=TipoEvento.ARRIBO, pid=2)

    with pytest.raises(FrozenInstanceError):
        e.tick = 3


def test_tiempo_agotado_sin_causa_se_rechaza():
    with pytest.raises(ValueError, match="causa"):
        Evento(tick=5, tipo=TipoEvento.TIEMPO_AGOTADO, pid=2)


def test_otro_tipo_con_causa_se_rechaza():
    with pytest.raises(ValueError, match="causa"):
        Evento(tick=5, tipo=TipoEvento.ARRIBO, pid=2, causa=Causa.QUANTUM)