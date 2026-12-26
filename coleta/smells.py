"""Mapeamento de ocorrencias do DPy para unidades, classificacao total/parcial/nenhuma e novos smells."""
from __future__ import annotations

from collections import Counter

from .dpy import Ocorrencia
from .unidades import _ini, classes_por_nome, unidade_classe, unidade_por_linha


def unidade_da_ocorrencia(fonte: str, o: Ocorrencia):
    """Unidade (AST) em que a ocorrencia cai, ou None.

    implementacao -> menor funcao que contem a linha; design -> ClassDef pelo nome (e linha como dica).
    """
    try:
        if o.nivel == "implementacao":
            return unidade_por_linha(fonte, o.linha) if o.linha > 0 else None
        return unidade_classe(fonte, o.classe, o.linha)
    except SyntaxError:
        return None


def ocorrencias_na_regiao(fonte: str, ocs: list[Ocorrencia], arquivo: str, ini: int, fim: int) -> list[Ocorrencia]:
    """Ocorrencias do arquivo cuja unidade esta dentro das linhas [ini, fim] (unidade + auxiliares novas)."""
    saida = []
    for o in ocs:
        if o.arquivo != arquivo:
            continue
        u = unidade_da_ocorrencia(fonte, o)
        if u is not None and ini <= u.linha_ini and u.linha_fim <= fim:
            saida.append(o)
    return saida


def classificar(antes: int, depois: int) -> str:
    """total: alvo deixou de ser reportado; parcial: diminuiu; nenhuma: manteve ou aumentou."""
    if depois == 0:
        return "total"
    if depois < antes:
        return "parcial"
    return "nenhuma"


def contar_tipos(ocs: list[Ocorrencia]) -> Counter:
    return Counter(o.tipo for o in ocs)


def novos_smells(antes: list[Ocorrencia], depois: list[Ocorrencia]) -> dict[str, int]:
    """Tipos presentes depois e ausentes na unidade original, com a quantidade."""
    tipos_antes = set(contar_tipos(antes))
    return {t: n for t, n in sorted(contar_tipos(depois).items()) if t not in tipos_antes}


def formatar_novos(d: dict[str, int]) -> str:
    return ";".join(f"{t}:{n}" for t, n in d.items())


def formatar_metricas(o: Ocorrencia) -> str:
    """Texto de metricas para o prompt: descricao da ocorrencia + metricas da unidade."""
    linhas = [f"- Finding: {o.descricao}"] if o.descricao else []
    for k, v in o.metricas.items():
        linhas.append(f"- {k}: {v}")
    return "\n".join(linhas) if linhas else "- (no metrics)"


def formatar_relatorio(ocs: list[Ocorrencia]) -> str:
    """Trecho do relatorio do DPy com os smells-alvo remanescentes (para nova_tentativa.txt)."""
    partes = []
    for o in ocs:
        cab = f"Smell: {o.tipo} (line {o.linha})" if o.linha else f"Smell: {o.tipo}"
        partes.append(cab + "\n" + formatar_metricas(o))
    return "\n\n".join(partes)
