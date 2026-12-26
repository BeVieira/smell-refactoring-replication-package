import ast
import textwrap

from coleta.unidades import (assinatura_preservada, parse_bloco, reindentar, substituir, unidade_classe,
                             unidade_de_linhas, unidade_por_linha, unidade_por_nome)

FONTE = textwrap.dedent('''\
    import os


    def livre(a, b):
        return a + b


    @decorador
    @outro(1)
    class Caixa:
        """Doc."""

        x = 1

        @property
        def valor(self):
            def interna():
                return 1
            return interna()

        async def assinc(self, n):
            return n


    class Outra:
        def valor(self):
            return 2
''')


def test_funcao_livre():
    u = unidade_por_linha(FONTE, 5)
    assert u.nome_qualificado == "livre" and (u.linha_ini, u.linha_fim) == (4, 5)
    assert u.codigo.startswith("def livre")


def test_metodo_com_decorador_inclui_decorador():
    u = unidade_por_linha(FONTE, 19)  # return interna()
    assert u.nome_qualificado == "Caixa.valor"
    assert u.codigo.splitlines()[0] == "    @property"
    assert u.indent == "    "


def test_funcao_aninhada_e_a_menor():
    u = unidade_por_linha(FONTE, 17)  # 'return 1' dentro de interna
    assert u.nome_qualificado == "Caixa.valor.interna"


def test_async():
    assert unidade_por_linha(FONTE, 22).nome_qualificado == "Caixa.assinc"


def test_linha_fora_de_funcao():
    assert unidade_por_linha(FONTE, 1) is None
    assert unidade_por_linha(FONTE, 13) is None  # corpo da classe


def test_classe_com_decoradores():
    u = unidade_classe(FONTE, "Caixa")
    assert u.linha_ini == 8 and u.codigo.splitlines()[0] == "@decorador"
    assert u.tipo == "classe" and u.linha_fim == 22


def test_classe_homonima_usa_linha_dica():
    fonte = "class A:\n    pass\n\n\nclass B:\n    class A:\n        pass\n"
    assert unidade_classe(fonte, "A", 6).nome_qualificado == "B.A"
    assert unidade_classe(fonte, "A", 1).nome_qualificado == "A"


def test_reindentar_e_substituir():
    u = unidade_por_nome(FONTE, "Outra.valor")
    novo, ini, fim = substituir(FONTE, u, "def valor(self):\n    x = 1\n    return x + 1\n")
    ast.parse(novo)
    assert "        x = 1\n        return x + 1" in novo
    assert (ini, fim) == (u.linha_ini, u.linha_ini + 2)
    assert novo.endswith("return x + 1\n")


def test_substituir_metodo_com_decorador_remove_decorador_antigo():
    u = unidade_por_nome(FONTE, "Caixa.valor")
    novo, _, _ = substituir(FONTE, u, "    def valor(self):\n        return 0\n")
    ast.parse(novo)
    assert "@property" not in novo.split("class Outra")[0].split("x = 1")[1]


def test_reindentar_preserva_quando_igual_e_linhas_vazias():
    assert reindentar("    a\n\n    b", "    ") == "    a\n\n    b\n"
    assert reindentar("a\n\nb\n", "  ") == "  a\n\n  b\n"


def test_parse_bloco_indentado():
    assert parse_bloco("    def f(self):\n        return 1\n")


def test_assinatura():
    u = unidade_por_nome(FONTE, "Outra.valor")
    assert assinatura_preservada(parse_bloco("def valor(self):\n    return 3\n"), u)
    assert assinatura_preservada(parse_bloco("class Outra:\n    def valor(self):\n        return 3\n"), u)
    assert not assinatura_preservada(parse_bloco("def valor(self, extra):\n    return 3\n"), u)
    assert not assinatura_preservada(parse_bloco("def outro(self):\n    return 3\n"), u)
    uc = unidade_classe(FONTE, "Caixa")
    assert assinatura_preservada(parse_bloco("class Caixa:\n    pass\n"), uc)
    assert not assinatura_preservada(parse_bloco("class Outro:\n    pass\n"), uc)


def test_unidade_de_linhas_roundtrip():
    u = unidade_por_nome(FONTE, "Caixa.assinc")
    v = unidade_de_linhas(FONTE, u.linha_ini, u.linha_fim, u.nome_qualificado, u.tipo)
    assert v == u
