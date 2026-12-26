"""Extracao do bloco de codigo da resposta do modelo."""
from __future__ import annotations

import re

_BLOCO = re.compile(r"```[ \t]*([A-Za-z0-9_+-]*)[ \t]*\r?\n(.*?)```", re.DOTALL)


def extrair_bloco(resposta: str) -> str | None:
    """Primeiro bloco ```python (ou ``` sem linguagem). Sem bloco, usa a resposta inteira.

    Blocos de outra linguagem (ex.: ```bash) sao ignorados. Retorna None se a resposta esta vazia.
    """
    for m in _BLOCO.finditer(resposta):
        if m.group(1).lower() in ("python", "py", "python3", ""):
            return m.group(2)
    # bloco aberto e nunca fechado (resposta cortada por num_predict)
    m = re.search(r"```[ \t]*(?:python|py|python3)?[ \t]*\r?\n(.*)$", resposta, re.DOTALL | re.IGNORECASE)
    if m:
        return m.group(1)
    return resposta if resposta.strip() else None
