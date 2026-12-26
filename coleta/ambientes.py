"""Copias de trabalho e ambientes virtuais (um por projeto), fora das pastas originais."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

IGNORAR = shutil.ignore_patterns(".git", ".venv", "venv", "__pycache__", ".pytest_cache", ".mypy_cache",
                                 ".ruff_cache", "*.egg-info", ".tox", ".coverage")


def commit_do_projeto(pasta: Path) -> str | None:
    try:
        return subprocess.run(["git", "-C", str(pasta), "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
    except Exception:
        return None


def conferir_commit(cfg, nome: str) -> tuple[bool, str | None]:
    h = commit_do_projeto(cfg.pasta_original(nome))
    return (h is not None and h.startswith(cfg.projeto(nome)["commit"])), h


def criar_copia_trabalho(cfg, nome: str, refazer: bool = False) -> Path:
    """Copia o projeto original (sem .git) para trabalho_dir/proj/<nome>. O original nunca e tocado."""
    destino = cfg.pasta_trabalho(nome)
    if destino.exists() and refazer:
        shutil.rmtree(destino)
    if not destino.exists():
        destino.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(cfg.pasta_original(nome), destino, ignore=IGNORAR)
    return destino


def _subst(cmd: list[str], py: Path) -> list[str]:
    return [c.replace("{py}", str(py)) for c in cmd]


def criar_ambiente(cfg, nome: str, log=print) -> Path:
    """Cria o venv (Python 3.12, uv) e instala o projeto a partir da COPIA DE TRABALHO (instalacao editavel)."""
    p = cfg.projeto(nome)
    trabalho = criar_copia_trabalho(cfg, nome)
    venv = cfg.venv(nome)
    py = cfg.python_venv(nome)
    if not py.exists():
        subprocess.run(["uv", "venv", "--python", "3.12", str(venv)], check=True)
    env = dict(os.environ)
    if p.get("uv_project_env"):
        env["UV_PROJECT_ENVIRONMENT"] = str(venv)
    cwd = trabalho / p["instalar_dir"]
    for cmd in p["instalar"]:
        log(f"[{nome}] {' '.join(_subst(cmd, py))}")
        subprocess.run(_subst(cmd, py), cwd=cwd, env=env, check=True)
    return py


class CopiaTrabalho:
    """Aplica uma versao refatorada de UM arquivo na copia de trabalho e garante a restauracao do original."""

    def __init__(self, cfg, projeto: str):
        self.cfg, self.projeto = cfg, projeto
        self.raiz = cfg.pasta_trabalho(projeto)
        self.original = cfg.pasta_original(projeto)
        self.marcador = cfg.trabalho_dir / "modificado" / f"{projeto}.txt"
        self.restaurar_pendente()

    def restaurar_pendente(self) -> None:
        if self.marcador.exists():
            arq = self.marcador.read_text(encoding="utf-8").strip()
            self.restaurar(arq)

    def aplicar(self, arquivo_rel: str, texto: str) -> None:
        self.marcador.parent.mkdir(parents=True, exist_ok=True)
        self.marcador.write_text(arquivo_rel, encoding="utf-8")
        with open(self.raiz / arquivo_rel, "w", encoding="utf-8", newline="") as f:
            f.write(texto)

    def restaurar(self, arquivo_rel: str) -> None:
        shutil.copyfile(self.original / arquivo_rel, self.raiz / arquivo_rel)
        if self.marcador.exists():
            self.marcador.unlink()
