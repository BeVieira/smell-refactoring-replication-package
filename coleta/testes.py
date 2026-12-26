"""Execucao da suite de testes de cada projeto (JUnit XML + cobertura) e comparacao com a linha de base."""
from __future__ import annotations

import json
import os
import signal
import subprocess
import time
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

PASSOU, FALHOU, ERRO, PULADO = "passed", "failed", "error", "skipped"


def parsear_junit(caminho: Path) -> dict[str, str]:
    """{test_id: status}. test_id = 'classname::name'."""
    res: dict[str, str] = {}
    raiz = ET.parse(caminho).getroot()
    for tc in raiz.iter("testcase"):
        tid = f"{tc.get('classname', '')}::{tc.get('name', '')}"
        st = PASSOU
        for filho in tc:
            if filho.tag in ("failure",):
                st = FALHOU
            elif filho.tag == "error":
                st = ERRO
            elif filho.tag == "skipped":
                st = PULADO
        # ids repetidos (parametrizacao sem id unico): o pior status prevalece
        ordem = {PASSOU: 0, PULADO: 1, FALHOU: 2, ERRO: 3}
        if tid not in res or ordem[st] > ordem[res[tid]]:
            res[tid] = st
    return res


@dataclass
class Comparacao:
    aprovados: int
    falhos: int
    erros: int
    pulados: int
    regredidos: list[str] = field(default_factory=list)
    novos_falhos: list[str] = field(default_factory=list)
    comportamento_preservado: bool = True


def comparar(base: dict[str, str], novo: dict[str, str]) -> Comparacao:
    """Compara por test id.

    regredido = passava na linha de base e agora falha, da erro ou desapareceu da execucao.
    preservado = nenhum teste falho/erro alem dos que ja falhavam na linha de base e nenhum regredido.
    """
    cont = {s: sum(1 for v in novo.values() if v == s) for s in (PASSOU, FALHOU, ERRO, PULADO)}
    ruins_base = {t for t, s in base.items() if s in (FALHOU, ERRO)}
    regredidos = sorted(t for t, s in base.items() if s == PASSOU and (t not in novo or novo[t] in (FALHOU, ERRO)))
    novos_falhos = sorted(t for t, s in novo.items() if s in (FALHOU, ERRO) and t not in ruins_base)
    return Comparacao(cont[PASSOU], cont[FALHOU], cont[ERRO], cont[PULADO], regredidos, novos_falhos,
                      not regredidos and not novos_falhos)


# ------------------------------------------------------------------ execucao

@dataclass
class ResultadoSuite:
    status: str  # 'ok' | 'timeout' | 'sem_junit'
    duracao_s: float
    junit: Path | None
    cobertura: Path | None
    codigo_saida: int | None = None


def rodar_suite(cfg, projeto: str, junit: Path, cobertura: Path | None, timeout_s: int | None = None,
                log_saida: Path | None = None) -> ResultadoSuite:
    p = cfg.projeto(projeto)
    py = cfg.python_venv(projeto)
    cwd = cfg.pasta_trabalho(projeto) / p["testes_dir"]
    cmd = [c.replace("{py}", str(py)) for c in p["testes_cmd"]]
    cmd += ["-q", "-p", "no:cacheprovider", f"--junitxml={junit}"]
    if cobertura is not None:
        cmd += list(p.get("cov_args", [])) + [f"--cov-report=json:{cobertura}"]
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONHASHSEED="0")
    junit.parent.mkdir(parents=True, exist_ok=True)
    if junit.exists():
        junit.unlink()
    if cobertura is not None and cobertura.exists():
        cobertura.unlink()
    t0 = time.monotonic()
    saida = open(log_saida, "wb") if log_saida else subprocess.DEVNULL
    proc = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=saida, stderr=subprocess.STDOUT, start_new_session=True)
    try:
        proc.wait(timeout=timeout_s or cfg["testes"]["timeout_s"])
        status = "ok"
    except subprocess.TimeoutExpired:
        os.killpg(proc.pid, signal.SIGKILL)
        proc.wait()
        status = "timeout"
    finally:
        if log_saida:
            saida.close()
    dur = time.monotonic() - t0
    if status == "ok" and not junit.exists():
        status = "sem_junit"
    return ResultadoSuite(status, dur, junit if junit.exists() else None,
                          cobertura if cobertura and cobertura.exists() else None, proc.returncode)


# ------------------------------------------------------------------ cobertura

def carregar_cobertura(caminho: Path, base_dir: Path, raiz_projeto: Path) -> dict[str, set[int]]:
    """{arquivo relativo a raiz do projeto: linhas executadas}, a partir do coverage.json."""
    dados = json.loads(Path(caminho).read_text(encoding="utf-8"))
    saida: dict[str, set[int]] = {}
    for arq, info in dados.get("files", {}).items():
        p = Path(arq)
        if not p.is_absolute():
            p = (base_dir / p).resolve()
        try:
            rel = p.relative_to(raiz_projeto.resolve()).as_posix()
        except ValueError:
            continue
        saida[rel] = set(info.get("executed_lines", []))
    return saida


def cobertura_da_unidade(cob: dict[str, set[int]] | None, arquivo: str, ini: int, fim: int) -> str:
    """coberta (>=1 linha executada) | nao_coberta | desconhecida (sem dados de cobertura)."""
    if cob is None:
        return "desconhecida"
    exec_ = cob.get(arquivo)
    if exec_ is None:
        return "nao_coberta"
    return "coberta" if any(ini <= l <= fim for l in exec_) else "nao_coberta"
