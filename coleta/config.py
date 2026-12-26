"""Carrega config.yaml (arquivo unico de configuracao)."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass
class Config:
    dados: dict[str, Any]
    arquivo: Path

    def __getitem__(self, k):
        return self.dados[k]

    def get(self, k, d=None):
        return self.dados.get(k, d)

    @property
    def base(self) -> Path:
        return self.arquivo.parent

    def _caminho(self, valor: str) -> Path:
        p = Path(os.path.expanduser(valor))
        return p if p.is_absolute() else (self.base / p).resolve()

    @property
    def projetos_dir(self) -> Path:
        return self._caminho(self.dados["projetos_dir"])

    @property
    def trabalho_dir(self) -> Path:
        return self._caminho(self.dados["trabalho_dir"])

    @property
    def resultados_dir(self) -> Path:
        return self._caminho(self.dados["resultados_dir"])

    @property
    def prompts_dir(self) -> Path:
        return self.base / "prompts"

    @property
    def dpy_caminho(self) -> Path:
        return Path(os.path.expanduser(os.environ.get("DPY_PATH") or self.dados["dpy"]["caminho"]))

    def projeto(self, nome: str) -> dict:
        return self.dados["projetos"][nome]

    def pasta_original(self, nome: str) -> Path:
        return self.projetos_dir / self.projeto(nome)["pasta"]

    def pasta_trabalho(self, nome: str) -> Path:
        return self.trabalho_dir / "proj" / nome

    def venv(self, nome: str) -> Path:
        return self.trabalho_dir / "venvs" / nome

    def python_venv(self, nome: str) -> Path:
        return self.venv(nome) / "bin" / "python"


def carregar(caminho: str | Path = "config.yaml") -> Config:
    caminho = Path(caminho).resolve()
    with open(caminho, encoding="utf-8") as f:
        return Config(yaml.safe_load(f), caminho)
