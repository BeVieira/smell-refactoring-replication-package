from coleta.respostas import extrair_bloco


def test_primeiro_bloco_python():
    r = "Aqui:\n```python\ndef f():\n    return 1\n```\nOutro:\n```python\nx=2\n```"
    assert extrair_bloco(r) == "def f():\n    return 1\n"


def test_bloco_sem_linguagem():
    assert extrair_bloco("```\nx = 1\n```") == "x = 1\n"


def test_ignora_bloco_de_outra_linguagem():
    assert extrair_bloco("```bash\nls\n```\n```python\nx = 1\n```") == "x = 1\n"


def test_sem_bloco_usa_resposta_inteira():
    assert extrair_bloco("def f():\n    pass") == "def f():\n    pass"


def test_vazio():
    assert extrair_bloco("  \n") is None


def test_bloco_nao_fechado():
    assert extrair_bloco("```python\ndef f():\n    pass\n") == "def f():\n    pass\n"
