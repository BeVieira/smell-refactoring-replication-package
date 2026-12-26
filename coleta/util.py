"""Utilidades: escrita atomica, normalizacao de nomes, hashes."""
from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import tempfile
from pathlib import Path
from typing import Any, Iterable


def escrever_atomico(caminho: Path, conteudo: str | bytes) -> None:
    """Escreve em arquivo temporario no mesmo diretorio e renomeia (atomico)."""
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    modo = "wb" if isinstance(conteudo, bytes) else "w"
    kwargs = {} if isinstance(conteudo, bytes) else {"encoding": "utf-8", "newline": ""}
    fd, tmp = tempfile.mkstemp(dir=caminho.parent, prefix=caminho.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, modo, **kwargs) as f:
            f.write(conteudo)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, caminho)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def escrever_json(caminho: Path, dados: Any) -> None:
    escrever_atomico(caminho, json.dumps(dados, ensure_ascii=False, indent=2, sort_keys=False))


def ler_json(caminho: Path) -> Any:
    return json.loads(Path(caminho).read_text(encoding="utf-8"))


def escrever_csv(caminho: Path, colunas: list[str], linhas: Iterable[dict]) -> None:
    import io

    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=colunas, extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    for l in linhas:
        w.writerow({c: l.get(c, "") for c in colunas})
    escrever_atomico(caminho, buf.getvalue())


def normalizar_modelo(modelo: str) -> str:
    """'qwen2.5-coder:14b' -> 'qwen2.5-coder_14b' (':' e invalido no Windows)."""
    return re.sub(r'[:/\\<>"|?*]', "_", modelo)


def nome_tipo(tipo: str) -> str:
    """'Long statement' -> 'LongStatement' (usado em case_id e nos arquivos few-shot)."""
    return "".join(p[:1].upper() + p[1:] for p in re.split(r"[^A-Za-z0-9]+", tipo) if p)


def sha256_texto(texto: str, n: int = 16) -> str:
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:n]


def eh_arquivo_de_teste(caminho_rel: str) -> bool:
    """Diretorios tests/ ou test/ e arquivos test_*.py / *_test.py (decisao da secao 4.2)."""
    partes = caminho_rel.replace("\\", "/").split("/")
    if any(p in ("tests", "test") for p in partes[:-1]):
        return True
    nome = partes[-1]
    return nome.startswith("test_") and nome.endswith(".py") or nome.endswith("_test.py")
