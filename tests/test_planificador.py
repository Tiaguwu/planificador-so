import pytest
from schedsim.planificador import Planificador

def test_la_clase_base_no_se_puede_instanciar():
    with pytest.raises(TypeError):
        Planificador()