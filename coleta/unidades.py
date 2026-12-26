"""Extracao e substituicao de unidades de codigo (funcao/metodo/classe) via ast."""
from __future__ import annotations

import ast
import textwrap
from dataclasses import dataclass

_DEFS = (ast.FunctionDef, ast.AsyncFunctionDef)
_TODOS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)


@dataclass
class Unidade:
    tipo: str  # 'funcao' | 'classe'
    nome_qualificado: str
    linha_ini: int  # 1-based, inclui decoradores
    linha_fim: int  # 1-based, inclusivo
    codigo: str  # com a indentacao original
    indent: str  # indentacao da primeira linha


def _ini(no: ast.AST) -> int:
    decs = getattr(no, "decorator_list", [])
    return min([no.lineno] + [d.lineno for d in decs])


def _percorrer(arvore: ast.AST):
    """Gera (no, nome_qualificado) para todo def/class, em pre-ordem."""

    def rec(no, prefixo):
        for filho in ast.iter_child_nodes(no):
            if isinstance(filho, _TODOS):
                qn = f"{prefixo}.{filho.name}" if prefixo else filho.name
                yield filho, qn
                yield from rec(filho, qn)
            else:
                yield from rec(filho, prefixo)

    yield from rec(arvore, "")


def _montar(fonte_linhas: list[str], no, qn: str) -> Unidade:
    ini, fim = _ini(no), no.end_lineno
    trecho = "".join(fonte_linhas[ini - 1 : fim])
    primeira = fonte_linhas[ini - 1]
    indent = primeira[: len(primeira) - len(primeira.lstrip(" \t"))]
    return Unidade("classe" if isinstance(no, ast.ClassDef) else "funcao", qn, ini, fim, trecho, indent)


def _linhas(fonte: str) -> list[str]:
    return fonte.splitlines(keepends=True)


def unidade_por_linha(fonte: str, linha: int) -> Unidade | None:
    """Menor FunctionDef/AsyncFunctionDef que contem `linha` (decoradores incluidos)."""
    arvore = ast.parse(fonte)
    melhor = None
    for no, qn in _percorrer(arvore):
        if isinstance(no, _DEFS) and _ini(no) <= linha <= no.end_lineno:
            if melhor is None or (no.end_lineno - _ini(no)) <= (melhor[0].end_lineno - _ini(melhor[0])):
                melhor = (no, qn)
    return _montar(_linhas(fonte), *melhor) if melhor else None


def classes_por_nome(fonte: str, nome: str) -> list[tuple[ast.ClassDef, str]]:
    return [(n, qn) for n, qn in _percorrer(ast.parse(fonte)) if isinstance(n, ast.ClassDef) and n.name == nome]


def unidade_classe(fonte: str, nome: str, linha_dica: int = 0) -> Unidade | None:
    """ClassDef de nome `nome`; se houver varias, a mais proxima de `linha_dica`."""
    cands = classes_por_nome(fonte, nome)
    if not cands:
        return None
    if len(cands) > 1 and linha_dica:
        cands.sort(key=lambda c: (0 if _ini(c[0]) <= linha_dica <= c[0].end_lineno else 1, abs(_ini(c[0]) - linha_dica)))
    no, qn = cands[0]
    return _montar(_linhas(fonte), no, qn)


def unidade_por_nome(fonte: str, nome_qualificado: str) -> Unidade | None:
    for no, qn in _percorrer(ast.parse(fonte)):
        if qn == nome_qualificado:
            return _montar(_linhas(fonte), no, qn)
    return None


def _indent_de(texto: str) -> str:
    for l in texto.splitlines():
        if l.strip():
            return l[: len(l) - len(l.lstrip(" \t"))]
    return ""


def parse_bloco(bloco: str) -> ast.Module:
    """Faz o parse de um bloco possivelmente indentado. Levanta SyntaxError se invalido."""
    try:
        return ast.parse(textwrap.dedent(bloco))
    except SyntaxError as e1:
        if _indent_de(bloco):
            try:
                return ast.parse("if 1:\n" + bloco)  # bloco indentado com linhas menos indentadas (strings)
            except SyntaxError:
                pass
        raise e1


def reindentar(bloco: str, indent_destino: str) -> str:
    """Ajusta a indentacao do bloco a da unidade original. Termina sempre com quebra de linha."""
    bloco = bloco.rstrip("\n") + "\n"
    atual = _indent_de(bloco)
    if atual == indent_destino:
        return bloco
    saida = []
    for l in bloco.splitlines(keepends=True):
        if not l.strip():
            saida.append(l)
            continue
        if atual and l.startswith(atual):
            l = l[len(atual) :]
        saida.append(indent_destino + l)
    return "".join(saida)


def substituir(fonte: str, unidade: Unidade, bloco: str) -> tuple[str, int, int]:
    """Substitui as linhas da unidade (decoradores incluidos) pelo bloco reindentado.

    Retorna (novo_fonte, linha_ini, linha_fim) da regiao substituida no novo arquivo.
    """
    linhas = _linhas(fonte)
    novo = reindentar(bloco, unidade.indent)
    n = len(novo.splitlines())
    resultado = "".join(linhas[: unidade.linha_ini - 1]) + novo + "".join(linhas[unidade.linha_fim :])
    return resultado, unidade.linha_ini, unidade.linha_ini + n - 1


def nomes_qualificados(arvore: ast.AST) -> dict[str, ast.AST]:
    return {qn: no for no, qn in _percorrer(arvore)}


def _assinatura(no: ast.AST) -> str:
    if isinstance(no, _DEFS):
        return ast.dump(no.args)
    return ""


def unidade_de_linhas(fonte: str, ini: int, fim: int, nome_qualificado: str, tipo: str) -> Unidade:
    """Reconstroi a unidade a partir do intervalo de linhas guardado no caso."""
    linhas = _linhas(fonte)
    primeira = linhas[ini - 1]
    indent = primeira[: len(primeira) - len(primeira.lstrip(" \t"))]
    return Unidade(tipo, nome_qualificado, ini, fim, "".join(linhas[ini - 1 : fim]), indent)


def assinatura_preservada(bloco_arvore: ast.AST, unidade: Unidade) -> bool:
    """True se o bloco devolvido contem a unidade com o mesmo nome (qualificado ou parcial).

    Para funcoes, tambem exige a mesma lista de argumentos. Para classes, so o nome.
    """
    achados = nomes_qualificados(bloco_arvore)
    alvo = unidade.nome_qualificado
    candidatos = [no for qn, no in achados.items() if qn == alvo or alvo.endswith("." + qn)]
    if not candidatos:
        return False
    if unidade.tipo == "funcao":
        orig = parse_bloco(unidade.codigo).body[0]
        return any(_assinatura(orig) == _assinatura(c) for c in candidatos)
    return True
