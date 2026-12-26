"""Templates de prompt (arquivos em prompts/), descricoes de smells e exemplos few-shot."""
from __future__ import annotations

import re
from pathlib import Path

import yaml

from .util import nome_tipo

MARCADOR_MODELO = "PREENCHER_EXEMPLO"
_VARS = re.compile(r"\{(codigo|tipo_smell|descricao_smell|metricas|exemplos|relatorio_dpy)\}")
_COMENTARIO = re.compile(r"<!--.*?-->", re.DOTALL)


class Prompts:
    def __init__(self, pasta: Path):
        self.pasta = Path(pasta)

    def template(self, nome: str) -> str:
        return (self.pasta / f"{nome}.txt").read_text(encoding="utf-8")

    def descricao(self, tipo: str) -> str:
        d = yaml.safe_load((self.pasta / "descricoes_smells.yaml").read_text(encoding="utf-8")) or {}
        if tipo not in d:
            raise KeyError(f"prompts/descricoes_smells.yaml sem descricao para o tipo '{tipo}'")
        return str(d[tipo]).strip()

    def arquivo_exemplos(self, tipo: str) -> Path:
        return self.pasta / "exemplos_few_shot" / f"{nome_tipo(tipo)}.md"

    def exemplos_validos(self, tipo: str) -> bool:
        f = self.arquivo_exemplos(tipo)
        return f.exists() and MARCADOR_MODELO not in f.read_text(encoding="utf-8")

    def tipos_sem_exemplos(self, tipos: list[str]) -> list[str]:
        return [t for t in tipos if not self.exemplos_validos(t)]

    def exemplos(self, tipo: str) -> str:
        txt = self.arquivo_exemplos(tipo).read_text(encoding="utf-8")
        return _COMENTARIO.sub("", txt).strip()

    def renderizar(self, estrategia_ou_template: str, **valores: str) -> str:
        """Substitui {variaveis} em uma unica passagem (chaves dentro do codigo nao sao tocadas)."""
        t = self.template(estrategia_ou_template)
        return _VARS.sub(lambda m: str(valores.get(m.group(1), m.group(0))), t)

    def primeira_tentativa(self, estrategia: str, codigo: str, tipo: str, metricas: str) -> str:
        v = {"codigo": codigo}
        if estrategia in ("especifico", "few_shot"):
            v.update(tipo_smell=tipo, descricao_smell=self.descricao(tipo), metricas=metricas)
        if estrategia == "few_shot":
            v["exemplos"] = self.exemplos(tipo)
        return self.renderizar(estrategia, **v)

    def nova_tentativa(self, codigo: str, relatorio_dpy: str) -> str:
        return self.renderizar("nova_tentativa", codigo=codigo, relatorio_dpy=relatorio_dpy)
