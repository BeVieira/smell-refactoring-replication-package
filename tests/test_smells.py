import textwrap

from coleta.dpy import Ocorrencia
from coleta.smells import classificar, formatar_novos, novos_smells, ocorrencias_na_regiao


def oc(tipo, linha, nivel="implementacao", classe="", arquivo="a.py"):
    return Ocorrencia(nivel, tipo, arquivo, classe, "", linha, "")


def test_classificar():
    assert classificar(2, 0) == "total"
    assert classificar(3, 1) == "parcial"
    assert classificar(2, 2) == "nenhuma"
    assert classificar(2, 5) == "nenhuma"


def test_novos_smells_so_tipos_inexistentes():
    antes = [oc("Long statement", 1), oc("Long statement", 2)]
    depois = [oc("Long statement", 5), oc("Magic number", 6), oc("Magic number", 7), oc("Complex method", 9)]
    d = novos_smells(antes, depois)
    assert d == {"Complex method": 1, "Magic number": 2}
    assert formatar_novos(d) == "Complex method:1;Magic number:2"
    assert novos_smells(antes, antes) == {}


FONTE = textwrap.dedent('''\
    def a():
        return 1


    def aux():
        return 2


    class C:
        def m(self):
            return 3
''')


def test_regiao_inclui_auxiliares_e_exclui_o_resto():
    ocs = [oc("X", 2), oc("X", 6), oc("X", 11), oc("D", 0, "design", "C")]
    # regiao = linhas 1..6 (a + aux)
    assert {o.linha for o in ocorrencias_na_regiao(FONTE, ocs, "a.py", 1, 6)} == {2, 6}
    # classe C (design, linha 0): so entra se a classe estiver na regiao
    assert [o.tipo for o in ocorrencias_na_regiao(FONTE, ocs, "a.py", 9, 11)] == ["X", "D"]
    assert ocorrencias_na_regiao(FONTE, ocs, "outro.py", 1, 11) == []


def test_regiao_ignora_ocorrencia_fora_de_unidade():
    assert ocorrencias_na_regiao(FONTE, [oc("X", 3)], "a.py", 1, 11) == []  # linha em branco entre defs
