import textwrap

from coleta.dpy import Ocorrencia, dividir_em_fatias
from coleta.selecao import contar_tipos, selecionar
from coleta.util import eh_arquivo_de_teste, nome_tipo, normalizar_modelo


def test_nomes():
    assert nome_tipo("Long statement") == "LongStatement"
    assert normalizar_modelo("qwen2.5-coder:14b") == "qwen2.5-coder_14b"


def test_arquivos_de_teste():
    assert eh_arquivo_de_teste("tests/a.py") and eh_arquivo_de_teste("pkg/test/a.py")
    assert eh_arquivo_de_teste("pkg/test_x.py") and eh_arquivo_de_teste("pkg/x_test.py")
    assert not eh_arquivo_de_teste("pkg/contest.py") and not eh_arquivo_de_teste("pkg/testing_utils.py")


def _projeto(tmp_path, n=15):
    corpo = "".join(f"def f{i}():\n    return {i}\n\n\n" for i in range(n))
    (tmp_path / "m.py").write_text(corpo)
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "t.py").write_text(corpo)
    ocs = [Ocorrencia("implementacao", "Magic number", "m.py", "", f"f{i}", 4 * i + 2, "") for i in range(n)]
    ocs += [Ocorrencia("implementacao", "Magic number", "tests/t.py", "", "f0", 2, "")] * 50  # ignoradas
    ocs += [Ocorrencia("implementacao", "Long statement", "m.py", "", "f0", 2, ""),
            Ocorrencia("implementacao", "Empty catch", "m.py", "", "f1", 6, ""),
            Ocorrencia("implementacao", "Alpha", "m.py", "", "f2", 10, ""),
            Ocorrencia("implementacao", "Alpha", "m.py", "", "f3", 14, ""),
            Ocorrencia("implementacao", "Fora", "m.py", "", "", 3, "")]  # linha entre defs
    return ocs


def test_ranking_sem_testes_e_desempate_alfabetico(tmp_path):
    r = contar_tipos(_projeto(tmp_path))
    assert r[0] == ("Magic number", 15) and r[1] == ("Alpha", 2)
    assert [t for t, _ in r[2:4]] == ["Empty catch", "Fora"]  # empate (1) -> ordem alfabetica


def test_selecao_deterministica_ate_10(tmp_path):
    ocs = _projeto(tmp_path)
    c1, d1, _ = selecionar(tmp_path, "p", ocs, 42)
    c2, _, _ = selecionar(tmp_path, "p", ocs, 42)
    assert [c.case_id for c in c1] == [c.case_id for c in c2]
    magic = [c for c in c1 if c.tipo_smell == "Magic number"]
    assert len(magic) == 10 and magic[0].case_id == "p-MagicNumber-01"
    assert len({c.nome_qualificado for c in magic}) == 10
    c3, _, _ = selecionar(tmp_path, "p", ocs, 7)
    assert [c.nome_qualificado for c in c3] != [c.nome_qualificado for c in c1]
    assert len(c1) == 10 + 2 + 1  # Alpha (2) e Empty catch (1); 'Fora' ficaria em 4o lugar


def test_descarte_antes_do_sorteio(tmp_path):
    ocs = _projeto(tmp_path)
    ocs = [o for o in ocs if o.tipo != "Magic number"] + [Ocorrencia("implementacao", "Fora", "m.py", "", "", 3, "")] * 3
    casos, desc, _ = selecionar(tmp_path, "p", ocs, 42, n_tipos=4)
    assert all(c.tipo_smell != "Fora" for c in casos)
    assert len(desc) >= 4 and "fora de qualquer" in desc[0]["motivo"]


def test_dividir_em_fatias():
    arqs = [("a/x.py", 600), ("a/y.py", 600), ("b/z.py", 300), ("c/w.py", 900), ("top.py", 100)]
    fs = dividir_em_fatias(arqs, 1000)
    assert sorted(f for g in fs for f in g) == sorted(a for a, _ in arqs)  # particao
    tam = dict(arqs)
    assert all(sum(tam[f] for f in g) <= 1000 for g in fs)
    assert len(dividir_em_fatias(arqs, 10_000)) == 1


def test_filtro_de_tamanho_antes_do_sorteio(tmp_path):
    grande = "def grande():\n" + "    x = 1\n" * 200
    pequena = "def pequena():\n    return 1\n"
    (tmp_path / "m.py").write_text(grande + "\n\n" + pequena)
    ocs = [Ocorrencia("implementacao", "Magic number", "m.py", "", "grande", 10, ""),
           Ocorrencia("implementacao", "Magic number", "m.py", "", "pequena", 205, "")]
    casos, desc, ranking = selecionar(tmp_path, "p", ocs, 42, max_linhas_unidade=150)
    assert [c.nome_qualificado for c in casos] == ["pequena"]
    assert len(desc) == 1 and "grande demais (201 linhas > 150)" in desc[0]["motivo"]
    assert ranking[0] == ("Magic number", 2)  # o ranking de tipos conta todas as ocorrencias
    casos2, _, _ = selecionar(tmp_path, "p", ocs, 42)
    assert len(casos2) == 2
