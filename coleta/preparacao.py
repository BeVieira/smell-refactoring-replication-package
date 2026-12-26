"""Etapa 1: linha de base dos testes, deteccao com o DPy e selecao dos casos."""
from __future__ import annotations

import json
import time
from pathlib import Path

from . import ambientes, ambiente_info
from .dpy import Detector, Ocorrencia, Relatorio
from .selecao import selecionar
from .testes import carregar_cobertura, cobertura_da_unidade, parsear_junit, rodar_suite
from .unidades import unidade_de_linhas
from .util import escrever_csv, escrever_json, ler_json

COLUNAS_CASOS = ["case_id", "projeto", "tipo_smell", "nivel", "arquivo", "nome_qualificado", "linha_ini", "linha_fim",
                 "metricas_originais", "cobertura", "n_ocorrencias_alvo", "unidade_tipo"]
COLUNAS_DESCARTADOS = ["projeto", "tipo_smell", "nivel", "arquivo", "classe", "metodo", "linha", "motivo"]


def dir_base(cfg, p): return cfg.resultados_dir / "linha_base" / p
def dir_dpy(cfg, p): return cfg.resultados_dir / "dpy" / "original" / p


def linha_base(cfg, projeto: str, refazer: bool = False, log=print) -> dict:
    d = dir_base(cfg, projeto)
    info = d / "tempo.json"
    if info.exists() and not refazer:
        return ler_json(info)
    if not cfg.python_venv(projeto).exists():
        ambientes.criar_ambiente(cfg, projeto, log)
    ambientes.criar_copia_trabalho(cfg, projeto)
    log(f"[{projeto}] linha de base: rodando a suite (junit + cobertura)...")
    d.mkdir(parents=True, exist_ok=True)
    # 1) sem cobertura: resultados por teste, no MESMO modo das verificacoes (xdist, sem pytest-cov)
    r = rodar_suite(cfg, projeto, d / "junit.xml", None, log_saida=d / "pytest.log")
    # 2) com cobertura: so para coverage.json (xdist + pytest-cov alterou o resultado de 1 teste do browser-use)
    rc = rodar_suite(cfg, projeto, d / "junit_cobertura.xml", d / "coverage.json", log_saida=d / "pytest_cobertura.log")
    res = parsear_junit(r.junit) if r.junit else {}
    cont = {s: sum(1 for v in res.values() if v == s) for s in ("passed", "failed", "error", "skipped")}
    dados = {"status": r.status, "duracao_s": round(r.duracao_s, 1), "codigo_saida": r.codigo_saida, **cont,
             "cobertura": rc.cobertura is not None, "duracao_cobertura_s": round(rc.duracao_s, 1)}
    escrever_json(info, dados)
    log(f"[{projeto}] linha de base: {dados}")
    return dados


def detectar(cfg, projeto: str, refazer: bool = False, log=print) -> Relatorio:
    d = dir_dpy(cfg, projeto)
    arq = d / "ocorrencias.json"
    if arq.exists() and not refazer:
        ocs = [Ocorrencia(**o) for o in ler_json(arq)["ocorrencias"]]
        return Relatorio(ocs, ler_json(arq)["fatias"])
    t0 = time.monotonic()
    rel = Detector(cfg, projeto).analisar_original(cfg.pasta_original(projeto), d)
    dur = time.monotonic() - t0
    escrever_json(arq, {"duracao_s": round(dur, 1), "fatias": rel.fatias, "modo": cfg["dpy"]["modo"],
                        "ocorrencias": [o.to_dict() for o in rel.ocorrencias]})
    log(f"[{projeto}] DPy ({cfg['dpy']['modo']}, {rel.fatias} fatia(s)): {len(rel.ocorrencias)} ocorrencias em {dur:.0f}s")
    return rel


def preparar(cfg, projetos: list[str], pular_testes: bool = False, refazer: bool = False, log=print) -> None:
    todos, descartados, rankings = [], [], []
    for p in projetos:
        ok, h = ambientes.conferir_commit(cfg, p)
        if not ok:
            raise SystemExit(f"[{p}] commit {h} diverge do fixado ({cfg.projeto(p)['commit']}). Abortando.")
        ambientes.criar_copia_trabalho(cfg, p)
        if not pular_testes:
            linha_base(cfg, p, refazer, log)
        rel = detectar(cfg, p, refazer, log)
        casos, desc, ranking = selecionar(cfg.pasta_original(p), p, rel.ocorrencias, cfg["semente"],
                                          cfg["n_tipos_por_projeto"], cfg["max_casos_por_tipo"],
                                          cfg.get("selecao", {}).get("max_linhas_unidade"))
        cob = None
        cj = dir_base(cfg, p) / "coverage.json"
        if cj.exists():
            cob = carregar_cobertura(cj, cfg.pasta_trabalho(p) / cfg.projeto(p)["testes_dir"], cfg.pasta_trabalho(p))
        for c in casos:
            c.cobertura = cobertura_da_unidade(cob, c.arquivo, c.linha_ini, c.linha_fim)
        todos += casos
        descartados += desc
        rankings += [{"projeto": p, "posicao": i, "tipo_smell": t, "ocorrencias": n} for i, (t, n) in enumerate(ranking, 1)]
        log(f"[{p}] top-3: {ranking[:3]} -> {len(casos)} casos, {len(desc)} descartados")
    # os arquivos globais so sao reescritos com os projetos pedidos mesclados aos ja existentes
    casos_json = cfg.resultados_dir / "casos.json"
    existentes = ler_json(casos_json) if casos_json.exists() else []
    novos = {c.projeto for c in todos}
    mesclados = [c for c in existentes if c["projeto"] not in novos] + [c.to_dict() for c in todos]
    ordem = {n: i for i, n in enumerate(cfg["projetos"])}
    mesclados.sort(key=lambda c: (ordem.get(c["projeto"], 99), c["case_id"]))
    escrever_json(casos_json, mesclados)
    escrever_csv(cfg.resultados_dir / "casos.csv", COLUNAS_CASOS,
                 [{**c, "metricas_originais": json.dumps(c["metricas_originais"], ensure_ascii=False)} for c in mesclados])
    antigos = cfg.resultados_dir / "casos_descartados.csv"
    import csv
    manter = []
    if antigos.exists():
        manter = [r for r in csv.DictReader(open(antigos, encoding="utf-8")) if r["projeto"] not in novos]
    escrever_csv(antigos, COLUNAS_DESCARTADOS, manter + descartados)
    rk = cfg.resultados_dir / "ranking_tipos.csv"
    manter = [r for r in csv.DictReader(open(rk, encoding="utf-8")) if r["projeto"] not in novos] if rk.exists() else []
    escrever_csv(rk, ["projeto", "posicao", "tipo_smell", "ocorrencias"], manter + rankings)
    ambiente_info.atualizar(cfg)
    log(f"casos.csv: {len(mesclados)} casos")


def carregar_casos(cfg, projetos: list[str] | None = None, limite: int | None = None) -> list[dict]:
    casos = ler_json(cfg.resultados_dir / "casos.json")
    if projetos:
        casos = [c for c in casos if c["projeto"] in projetos]
    if limite:
        vistos: dict[str, int] = {}
        saida = []
        for c in casos:
            if vistos.get(c["projeto"], 0) < limite:
                saida.append(c)
                vistos[c["projeto"]] = vistos.get(c["projeto"], 0) + 1
        casos = saida
    return casos
