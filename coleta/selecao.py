"""Etapa 1: selecao dos casos (3 tipos mais frequentes por projeto, ate 10 ocorrencias, semente fixa)."""
from __future__ import annotations

import random
from collections import Counter
from dataclasses import dataclass, asdict, field
from pathlib import Path

from .dpy import Ocorrencia
from .smells import ocorrencias_na_regiao  # noqa: F401  (reexport p/ conveniencia)
from .unidades import Unidade, unidade_classe, unidade_por_linha
from .util import eh_arquivo_de_teste, nome_tipo


@dataclass
class Caso:
    case_id: str
    projeto: str
    tipo_smell: str
    nivel: str
    arquivo: str
    nome_qualificado: str
    linha_ini: int
    linha_fim: int
    n_ocorrencias_alvo: int
    metricas_originais: dict
    descricao_dpy: str
    cobertura: str = "desconhecida"
    unidade_tipo: str = "funcao"

    def to_dict(self):
        return asdict(self)


def mapear_unidade(raiz: Path, o: Ocorrencia) -> tuple[Unidade | None, str]:
    """(unidade, motivo_descarte). Descarta ocorrencias que nao caem em nenhuma unidade."""
    arq = raiz / o.arquivo
    try:
        fonte = arq.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        return None, f"arquivo ilegivel: {e}"
    try:
        if o.nivel == "implementacao":
            if o.linha <= 0:
                return None, "linha invalida (0) no relatorio do DPy"
            u = unidade_por_linha(fonte, o.linha)
            return (u, "") if u else (None, "linha fora de qualquer funcao/metodo (codigo de modulo ou corpo de classe)")
        u = unidade_classe(fonte, o.classe, o.linha)
        return (u, "") if u else (None, f"classe '{o.classe}' nao encontrada no arquivo")
    except SyntaxError as e:
        return None, f"arquivo com erro de sintaxe: {e}"


def contar_tipos(ocs: list[Ocorrencia]) -> list[tuple[str, int]]:
    """Frequencia por tipo (impl + design, sem testes), ordenada por contagem desc e nome asc (desempate)."""
    c = Counter(o.tipo for o in ocs if not eh_arquivo_de_teste(o.arquivo))
    return sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))


def selecionar(raiz: Path, projeto: str, ocs: list[Ocorrencia], semente: int, n_tipos: int = 3,
               max_por_tipo: int = 10, max_linhas_unidade: int | None = None) -> tuple[list[Caso], list[dict], list[tuple[str, int]]]:
    """Retorna (casos, descartados, ranking_de_tipos).

    - ocorrencias em testes sao ignoradas (contagem e selecao);
    - descartes (sem unidade, ou unidade maior que `max_linhas_unidade` linhas) acontecem ANTES do sorteio;
    - ocorrencias do mesmo tipo na mesma unidade viram UM caso (n_ocorrencias_alvo guarda a contagem);
    - o sorteio usa random.Random(semente) sobre lista ordenada por (arquivo, linha).
    """
    ranking = contar_tipos(ocs)
    top = [t for t, _ in ranking[:n_tipos]]
    casos: list[Caso] = []
    descartados: list[dict] = []
    for tipo in top:
        do_tipo = sorted((o for o in ocs if o.tipo == tipo and not eh_arquivo_de_teste(o.arquivo)),
                         key=lambda o: (o.arquivo, o.linha, o.classe, o.metodo))
        por_unidade: dict[tuple[str, str], tuple[Unidade, list[Ocorrencia]]] = {}
        for o in do_tipo:
            u, motivo = mapear_unidade(raiz, o)
            if u is None:
                descartados.append({"projeto": projeto, "tipo_smell": tipo, "nivel": o.nivel, "arquivo": o.arquivo,
                                    "classe": o.classe, "metodo": o.metodo, "linha": o.linha, "motivo": motivo})
                continue
            n_linhas = u.linha_fim - u.linha_ini + 1
            if max_linhas_unidade and n_linhas > max_linhas_unidade:
                descartados.append({"projeto": projeto, "tipo_smell": tipo, "nivel": o.nivel, "arquivo": o.arquivo,
                                    "classe": o.classe, "metodo": o.metodo, "linha": o.linha,
                                    "motivo": f"unidade grande demais ({n_linhas} linhas > {max_linhas_unidade}): "
                                              f"{u.nome_qualificado}"})
                continue
            por_unidade.setdefault((o.arquivo, u.nome_qualificado), (u, []))[1].append(o)
        candidatos = sorted(por_unidade.values(), key=lambda t: (t[1][0].arquivo, t[1][0].linha, t[0].nome_qualificado))
        rng = random.Random(semente)
        sorteados = rng.sample(candidatos, min(max_por_tipo, len(candidatos)))
        sorteados.sort(key=lambda t: (t[1][0].arquivo, t[1][0].linha, t[0].nome_qualificado))
        for i, (u, os_) in enumerate(sorteados, 1):
            o = os_[0]
            casos.append(Caso(f"{projeto}-{nome_tipo(tipo)}-{i:02d}", projeto, tipo, o.nivel, o.arquivo,
                              u.nome_qualificado, u.linha_ini, u.linha_fim, len(os_), o.metricas,
                              " | ".join(x.descricao for x in os_)[:1000], unidade_tipo=u.tipo))
    return casos, descartados, ranking
