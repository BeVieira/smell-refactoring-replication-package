"""Gera resultados/ambiente.json (SO, CPU, GPU, RAM, versoes, digests, commits, semente, num_ctx, k, datas)."""
from __future__ import annotations

import datetime as dt
import platform
import subprocess
from pathlib import Path

from .util import escrever_json, ler_json


def _cmd(args: list[str]) -> str:
    try:
        return subprocess.run(args, capture_output=True, text=True, timeout=30).stdout.strip()
    except Exception:  # noqa: BLE001
        return ""


def _cpu() -> str:
    for l in Path("/proc/cpuinfo").read_text().splitlines():
        if l.startswith("model name"):
            return l.split(":", 1)[1].strip()
    return platform.processor()


def _ram() -> str:
    for l in Path("/proc/meminfo").read_text().splitlines():
        if l.startswith("MemTotal"):
            return f"{int(l.split()[1]) / 1024 / 1024:.1f} GiB (visivel ao WSL)"
    return ""


def atualizar(cfg, ollama=None, finalizar: bool = False) -> None:
    from . import ambientes

    caminho = cfg.resultados_dir / "ambiente.json"
    dados = ler_json(caminho) if caminho.exists() else {}
    agora = dt.datetime.now().astimezone().isoformat(timespec="seconds")
    dados.setdefault("inicio", agora)
    dados["ultima_atualizacao"] = agora
    if finalizar:
        dados["fim"] = agora
    dados["so"] = platform.platform()
    dados["cpu"] = _cpu()
    dados["ram"] = _ram()
    dados["gpu"] = _cmd(["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"])
    dados["python"] = platform.python_version()
    dados["uv"] = _cmd(["uv", "--version"])
    dados["dpy"] = _cmd([str(cfg.dpy_caminho), "version"]).splitlines()[:1]
    dados["dpy_licenca"] = "academica (registrada no Windows)" if cfg.dpy_caminho.suffix.lower() == ".exe" else ""
    dados["dpy_modo"] = cfg["dpy"]["modo"]
    if cfg["dpy"]["modo"] == "fatiado":
        dados["dpy_aviso"] = ("MODO FATIADO TEMPORARIO (DPy trial, limite de 10 mil linhas): smells de design "
                              "podem diferir da analise do projeto inteiro. Nao usar como resultado final.")
    if ollama is not None:
        try:
            dados["ollama"] = ollama.versao()
            dados["modelos_digest"] = {m: ollama.digest_de(m) for m in cfg["modelos"]}
        except Exception as e:  # noqa: BLE001
            dados["ollama"] = f"indisponivel: {e}"
    dados["projetos_commits"] = {n: ambientes.commit_do_projeto(cfg.pasta_original(n)) for n in cfg["projetos"]}
    dados["semente"] = cfg["semente"]
    dados["num_ctx"] = cfg["ollama"]["num_ctx"]
    dados["k_tentativas"] = cfg["k_tentativas"]
    dados["config"] = cfg.dados
    escrever_json(caminho, dados)
