"""Valida que o DPy rodado so no arquivo reporta os mesmos smells de IMPLEMENTACAO que o projeto inteiro."""
from __future__ import annotations

from pathlib import Path

from .dpy import Detector
from .preparacao import carregar_casos, dir_dpy
from .dpy import Ocorrencia
from .util import escrever_csv, ler_json


def _chave(o: Ocorrencia):
    return (o.tipo, o.classe, o.metodo, o.linha, o.descricao, tuple(sorted(o.metricas.items())))


def validar(cfg, projetos: list[str], log=print) -> bool:
    casos = [c for c in carregar_casos(cfg, projetos) if c["nivel"] == "implementacao"]
    arquivos = sorted({(c["projeto"], c["arquivo"]) for c in casos})
    linhas, todos_iguais = [], True
    for proj, arq in arquivos:
        full = [Ocorrencia(**o) for o in ler_json(dir_dpy(cfg, proj) / "ocorrencias.json")["ocorrencias"]]
        f = {_chave(o) for o in full if o.arquivo == arq and o.nivel == "implementacao"}
        texto = (cfg.pasta_original(proj) / arq).read_text(encoding="utf-8")
        det = Detector(cfg, proj)
        rel = det.analisar_arquivo_unico(texto, arq, cfg.trabalho_dir / "dpy_validacao" / proj)
        u = {_chave(o) for o in rel.ocorrencias if o.nivel == "implementacao"}
        iguais = f == u
        todos_iguais &= iguais
        linhas.append({"projeto": proj, "arquivo": arq, "n_projeto_inteiro": len(f), "n_arquivo_unico": len(u),
                       "iguais": iguais, "so_no_projeto": len(f - u), "so_no_arquivo": len(u - f)})
        log(f"[{proj}] {arq}: {len(f)} vs {len(u)} -> {'OK' if iguais else 'DIFERE'}")
    escrever_csv(cfg.resultados_dir / "validacao_dpy_arquivo.csv",
                 ["projeto", "arquivo", "n_projeto_inteiro", "n_arquivo_unico", "iguais", "so_no_projeto", "so_no_arquivo"],
                 linhas)
    log(f"arquivos validados: {len(linhas)}; todos iguais: {todos_iguais}")
    return todos_iguais
