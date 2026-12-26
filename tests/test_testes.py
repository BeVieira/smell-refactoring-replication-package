from coleta.testes import cobertura_da_unidade, comparar, parsear_junit

XML = """<?xml version="1.0"?><testsuites><testsuite>
<testcase classname="t.A" name="ok"/>
<testcase classname="t.A" name="falha"><failure message="x"/></testcase>
<testcase classname="t.A" name="erro"><error message="x"/></testcase>
<testcase classname="t.A" name="pulado"><skipped/></testcase>
</testsuite></testsuites>"""


def test_parse(tmp_path):
    f = tmp_path / "j.xml"
    f.write_text(XML)
    assert parsear_junit(f) == {"t.A::ok": "passed", "t.A::falha": "failed", "t.A::erro": "error",
                                "t.A::pulado": "skipped"}


BASE = {"a": "passed", "b": "passed", "c": "failed", "d": "skipped"}


def test_igual_a_base_preserva():
    c = comparar(BASE, dict(BASE))
    assert c.comportamento_preservado and c.regredidos == [] and c.falhos == 1


def test_falha_ja_existente_nao_conta():
    assert comparar(BASE, {**BASE, "c": "error"}).comportamento_preservado


def test_regressao():
    c = comparar(BASE, {**BASE, "a": "failed", "b": "error"})
    assert not c.comportamento_preservado and c.regredidos == ["a", "b"]


def test_teste_novo_falho_e_ausente():
    assert not comparar(BASE, {**BASE, "novo": "failed"}).comportamento_preservado
    c = comparar(BASE, {k: v for k, v in BASE.items() if k != "a"})
    assert c.regredidos == ["a"] and not c.comportamento_preservado


def test_cobertura():
    cob = {"x.py": {5, 6}}
    assert cobertura_da_unidade(cob, "x.py", 4, 7) == "coberta"
    assert cobertura_da_unidade(cob, "x.py", 10, 12) == "nao_coberta"
    assert cobertura_da_unidade(cob, "y.py", 1, 2) == "nao_coberta"
    assert cobertura_da_unidade(None, "x.py", 1, 2) == "desconhecida"
