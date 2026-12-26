"""CLI: ambientes | preparar | executar | resumo."""
from __future__ import annotations

import argparse
import sys

from .config import carregar


def _lista(v: str | None) -> list[str] | None:
    return [x.strip() for x in v.split(",") if x.strip()] if v else None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="coleta", description=__doc__)
    ap.add_argument("--config", default="config.yaml")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def comum(sp, execucao=False):
        sp.add_argument("--projetos", help="lista separada por virgulas (padrao: todos)")
        if execucao:
            sp.add_argument("--modelos", help="lista separada por virgulas (padrao: config)")
            sp.add_argument("--estrategias", help="lista separada por virgulas (padrao: config)")
            sp.add_argument("--limite-casos", type=int, help="modo piloto: N casos por projeto")

    sp = sub.add_parser("ambientes", help="copia de trabalho + venv (Python 3.12, uv) de cada projeto")
    comum(sp)
    sp = sub.add_parser("preparar", help="linha de base, DPy e selecao de casos")
    comum(sp)
    sp.add_argument("--pular-testes", action="store_true", help="nao rodar a linha de base dos testes")
    sp.add_argument("--refazer", action="store_true", help="refaz linha de base e deteccao ja existentes")
    sp = sub.add_parser("executar", help="refatoracao guiada + verificacoes (retomavel)")
    comum(sp, True)
    sp.add_argument("--dry-run", action="store_true", help="monta os prompts sem chamar o LLM")
    sp = sub.add_parser("validar-dpy-arquivo", help="confere DPy so no arquivo x projeto inteiro (smells de implementacao)")
    comum(sp)
    sp = sub.add_parser("resumo", help="regenera os CSVs e imprime um resumo")
    comum(sp, True)

    a = ap.parse_args(argv)
    cfg = carregar(a.config)
    projetos = _lista(a.projetos) or list(cfg["projetos"])
    desconhecidos = [p for p in projetos if p not in cfg["projetos"]]
    if desconhecidos:
        ap.error(f"projetos desconhecidos: {desconhecidos}")

    if a.cmd == "ambientes":
        from . import ambientes
        for p in projetos:
            ambientes.criar_ambiente(cfg, p)
        return 0
    if a.cmd == "preparar":
        from .preparacao import preparar
        preparar(cfg, projetos, a.pular_testes, a.refazer)
        return 0
    if a.cmd == "validar-dpy-arquivo":
        from .validacao import validar
        return 0 if validar(cfg, projetos) else 1
    modelos = _lista(a.modelos) or list(cfg["modelos"])
    estrategias = _lista(a.estrategias) or list(cfg["estrategias"])
    from .execucao import Executor, gerar_tabelas, imprimir_resumo
    if a.cmd == "executar":
        return Executor(cfg, projetos, modelos, estrategias, a.limite_casos, a.dry_run).rodar()
    gerar_tabelas(cfg)
    imprimir_resumo(cfg)
    return 0


if __name__ == "__main__":
    sys.exit(main())
