from coleta.prompts import MARCADOR_MODELO, Prompts


def _pasta(tmp_path):
    (tmp_path / "exemplos_few_shot").mkdir()
    (tmp_path / "especifico.txt").write_text("{tipo_smell}|{descricao_smell}|{metricas}|{codigo}")
    (tmp_path / "few_shot.txt").write_text("{exemplos}|{codigo}")
    (tmp_path / "generico.txt").write_text("{codigo}")
    (tmp_path / "descricoes_smells.yaml").write_text("Long statement: linha longa\n")
    return Prompts(tmp_path)


def test_renderizacao_nao_toca_chaves_do_codigo(tmp_path):
    p = _pasta(tmp_path)
    cod = "d = {codigo}\nx = {tipo_smell}"
    assert p.renderizar("generico", codigo=cod) == cod
    assert p.primeira_tentativa("especifico", "c", "Long statement", "m") == "Long statement|linha longa|m|c"


def test_few_shot_recusa_modelo_e_ausente(tmp_path):
    p = _pasta(tmp_path)
    assert p.tipos_sem_exemplos(["Long statement"]) == ["Long statement"]  # ausente
    (tmp_path / "exemplos_few_shot" / "LongStatement.md").write_text(f"<!-- x -->\n{MARCADOR_MODELO}\n")
    assert p.tipos_sem_exemplos(["Long statement"]) == ["Long statement"]  # modelo nao preenchido
    (tmp_path / "exemplos_few_shot" / "LongStatement.md").write_text("<!-- guia -->\n## Exemplo 1\nok\n")
    assert p.tipos_sem_exemplos(["Long statement"]) == []
    assert p.exemplos("Long statement") == "## Exemplo 1\nok"
