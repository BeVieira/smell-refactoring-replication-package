"""Execucao do DPy (Designite para Python), parse dos relatorios JSON e fatiamento (modo trial)."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import time
from dataclasses import dataclass, field, asdict
from pathlib import Path

from .util import eh_arquivo_de_teste, escrever_json


_IGNORAR = shutil.ignore_patterns(".git", ".venv", "venv", "__pycache__", ".pytest_cache", ".mypy_cache",
                                  ".ruff_cache", "*.egg-info", ".tox", ".coverage")


class TrialExcedido(RuntimeError):
    """O DPy (versao trial) recusou o tamanho da entrada."""


@dataclass
class Ocorrencia:
    nivel: str  # 'implementacao' | 'design'
    tipo: str
    arquivo: str  # relativo a raiz do projeto, separador '/'
    classe: str
    metodo: str
    linha: int
    descricao: str
    metricas: dict = field(default_factory=dict)
    pacote: str = ""
    modulo: str = ""

    def to_dict(self):
        return asdict(self)


@dataclass
class Relatorio:
    ocorrencias: list[Ocorrencia]
    fatias: int = 1

    def sem_testes(self) -> list[Ocorrencia]:
        return [o for o in self.ocorrencias if not eh_arquivo_de_teste(o.arquivo)]


# --------------------------------------------------------------------------- parse

def _linha(v) -> int:
    """'Line no' pode ser '14' ou um intervalo '20 - 47' (usa o inicio)."""
    m = re.match(r"\s*(\d+)", str(v or ""))
    return int(m.group(1)) if m else 0


def _para_wsl(caminho: str) -> str:
    """'C:\\Users\\x\\a.py' (relatorio do DPy.exe) -> '/mnt/c/Users/x/a.py'."""
    m = re.match(r"^([A-Za-z]):[\\/](.*)$", caminho)
    if m:
        return f"/mnt/{m.group(1).lower()}/" + m.group(2).replace("\\", "/")
    return caminho


def _win(p: Path) -> str:
    """Caminho WSL -> caminho Windows (wslpath -w), para chamar o DPy.exe pela interoperabilidade."""
    return subprocess.run(["wslpath", "-w", str(p)], capture_output=True, text=True, check=True).stdout.strip()


def _rel(caminho_abs: str, raiz: Path) -> str:
    p = Path(_para_wsl(caminho_abs))
    try:
        return p.relative_to(raiz).as_posix()
    except ValueError:
        return p.as_posix()


def _achar(pasta: Path, sufixo: str) -> Path | None:
    achados = sorted(pasta.glob(f"*_{sufixo}.json"))
    return achados[0] if achados else None


def _carregar(pasta: Path, sufixo: str) -> list[dict]:
    f = _achar(pasta, sufixo)
    return json.loads(f.read_text(encoding="utf-8")) if f else []


def parsear_relatorio(pasta: Path, raiz_analisada: Path) -> list[Ocorrencia]:
    """Le os JSON do DPy em `pasta`. Caminhos absolutos sao relativizados a `raiz_analisada`.

    Arquivos: *_implementation_smells.json, *_design_smells.json, *_function_metrics.json,
    *_class_module_metrics.json (ver README, secao "Formato do DPy").
    """
    impl = _carregar(pasta, "implementation_smells")
    des = _carregar(pasta, "design_smells")
    fm = _carregar(pasta, "function_metrics")
    cm = _carregar(pasta, "class_module_metrics")

    # metricas de funcao nao trazem 'File': chave (Package, Module, Class, Method)
    idx_f: dict[tuple, dict] = {}
    for m in fm:
        k = (m["Package"], m["Module"], m["Class"], m["Method"])
        idx_f.setdefault(k, {kk: m[kk] for kk in ("LOC", "CC", "PC") if kk in m})
    idx_c: dict[tuple, dict] = {}
    for m in cm:
        if m.get("Class"):
            k = (_rel(m["File"], raiz_analisada), m["Class"])
            idx_c.setdefault(k, {kk: v for kk, v in m.items() if kk not in ("Project", "Package", "Module", "Class", "File")})

    saida: list[Ocorrencia] = []
    for s in impl:
        arq = _rel(s["File"], raiz_analisada)
        met = idx_f.get((s["Package"], s["Module"], s["Class"], s["Method"]), {})
        saida.append(Ocorrencia("implementacao", s["Smell"], arq, s.get("Class", ""), s.get("Method", ""),
                                _linha(s.get("Line no")), s.get("Description", ""), met, s["Package"], s["Module"]))
    for s in des:
        arq = _rel(s["File"], raiz_analisada)
        met = idx_c.get((arq, s["Class"]), {})
        saida.append(Ocorrencia("design", s["Smell"], arq, s.get("Class", ""), "",
                                _linha(s.get("Line no")), s.get("Description", ""), met, s["Package"], s["Module"]))
    return saida


# --------------------------------------------------------------------------- fatiamento

def _contar_linhas(p: Path) -> int:
    with open(p, "rb") as f:
        return sum(1 for _ in f)


def listar_fontes(raiz: Path) -> list[tuple[str, int]]:
    """Arquivos .py nao-teste do projeto: (caminho relativo, linhas), ordenados."""
    ignorar = {".git", "node_modules", "__pycache__", ".venv", "venv", ".tox", "build", "dist"}
    saida = []
    for p in sorted(raiz.rglob("*.py")):
        rel = p.relative_to(raiz)
        if any(part in ignorar or part.endswith(".egg-info") for part in rel.parts):
            continue
        r = rel.as_posix()
        if eh_arquivo_de_teste(r):
            continue
        saida.append((r, _contar_linhas(p)))
    return saida


def dividir_em_fatias(arquivos: list[tuple[str, int]], max_linhas: int) -> list[list[str]]:
    """Agrupa arquivos em fatias com no maximo `max_linhas` linhas, preservando a coesao por diretorio.

    Uma subarvore que cabe inteira vira uma fatia; as que nao cabem sao divididas por subdiretorio;
    grupos vizinhos pequenos sao fundidos de forma gulosa.
    """

    def total(fs):
        return sum(n for _, n in fs)

    def por_arquivo(fs):
        grupos, atual, soma = [], [], 0
        for f, n in fs:
            if atual and soma + n > max_linhas:
                grupos.append(atual)
                atual, soma = [], 0
            atual.append((f, n))
            soma += n
        if atual:
            grupos.append(atual)
        return grupos

    def rec(fs, nivel):
        if total(fs) <= max_linhas:
            return [fs]
        proprios = [x for x in fs if x[0].count("/") == nivel]
        filhos: dict[str, list] = {}
        for x in fs:
            if x[0].count("/") > nivel:
                filhos.setdefault(x[0].split("/")[nivel], []).append(x)
        partes = por_arquivo(proprios) if proprios else []
        for nome in sorted(filhos):
            partes.extend(rec(filhos[nome], nivel + 1))
        # fusao gulosa de partes vizinhas
        fundidas, atual = [], []
        for p in partes:
            if atual and total(atual) + total(p) > max_linhas:
                fundidas.append(atual)
                atual = []
            atual = atual + p
        if atual:
            fundidas.append(atual)
        return fundidas

    return [[f for f, _ in g] for g in rec(sorted(arquivos), 0)]


def _copiar_fatia(raiz: Path, arquivos: list[str], destino: Path) -> None:
    if destino.exists():
        shutil.rmtree(destino)
    for rel in arquivos:
        d = destino / rel
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(raiz / rel, d)
    # __init__.py dos diretorios ancestrais (o DPy infere pacotes pela estrutura)
    for rel in arquivos:
        pai = Path(rel).parent
        while str(pai) != ".":
            ini = raiz / pai / "__init__.py"
            alvo = destino / pai / "__init__.py"
            if ini.exists() and not alvo.exists():
                shutil.copy2(ini, alvo)
            pai = pai.parent


# --------------------------------------------------------------------------- execucao

class Detector:
    def __init__(self, cfg, projeto: str):
        self.cfg = cfg
        self.projeto = projeto
        d = cfg["dpy"]
        self.modo = d["modo"]
        self.max_linhas = int(d["max_linhas_fatia"])
        self.timeout = int(d["timeout_s"])
        self.exe = cfg.dpy_caminho
        self.windows = self.exe.suffix.lower() == ".exe"  # DPy.exe via interoperabilidade (licenca registrada no Windows)
        self.espelho = Path(d.get("espelho_dir", "/mnt/c/tcc_dpy/espelho")) / projeto
        self.tmp = cfg.trabalho_dir / "dpy_tmp" / projeto
        if self.windows:  # o DPy.exe precisa enxergar a entrada: area do Windows (/mnt/c), nao o sistema de arquivos do WSL
            self.tmp = self.espelho.parent / "_tmp" / projeto

    # execucao de uma analise (diretorio) ------------------------------------
    def _rodar(self, entrada: Path, saida: Path) -> None:
        if saida.exists():
            shutil.rmtree(saida)
        saida.mkdir(parents=True)
        conv = _win if self.windows else str
        # No modo completo (licenca registrada) uma recusa de "trial" e falha intermitente de licenca, nao limite real:
        # tenta de novo (ate 3 vezes no total, com pausa) antes de desistir. Ver DECISOES_otimizacao.md.
        tentativas = 3 if self.modo == "completo" else 1
        for i in range(tentativas):
            if i:
                time.sleep(10 * i)
                shutil.rmtree(saida, ignore_errors=True)
                saida.mkdir(parents=True)
            proc = subprocess.run([str(self.exe), "analyze", "-i", conv(entrada), "-o", conv(saida), "-f", "json"],
                                  capture_output=True, text=True, timeout=self.timeout)
            texto = proc.stdout + proc.stderr
            recusou = "trial version allows" in texto or (proc.returncode == 0 and not list(saida.glob("*_smells.json"))
                                                          and "Trial" in texto)
            if not recusou:
                break
            self.recusas_trial = getattr(self, "recusas_trial", 0) + 1
        if recusou:
            raise TrialExcedido(f"DPy trial recusou {entrada}")
        if not list(saida.glob("*_smells.json")):
            raise RuntimeError(f"DPy nao gerou relatorio em {entrada}:\n{texto[-1500:]}")
        if proc.returncode != 0:
            raise RuntimeError(f"DPy falhou ({proc.returncode}) em {entrada}:\n{texto[-2000:]}")

    def _analisar_fatia(self, raiz: Path, arquivos: list[str], saida: Path,
                        trocar: tuple[str, str] | None = None) -> list[Ocorrencia]:
        entrada = self.tmp / "entrada"
        _copiar_fatia(raiz, arquivos, entrada)
        if trocar:
            (entrada / trocar[0]).write_text(trocar[1], encoding="utf-8", newline="")
        self._rodar(entrada, saida)
        return parsear_relatorio(saida, entrada)

    # API publica -------------------------------------------------------------
    def analisar_original(self, raiz: Path, saida: Path) -> Relatorio:
        """Analisa o projeto inteiro (modo completo) ou todas as fatias (modo fatiado).

        Grava o relatorio bruto em `saida` e, no modo fatiado, `fatias.json` com a particao dos arquivos.
        """
        saida.mkdir(parents=True, exist_ok=True)
        if self.modo == "completo":
            self._rodar(raiz, saida / "completo")
            ocs = parsear_relatorio(saida / "completo", raiz)
            return Relatorio(ocs, 1)
        fontes = listar_fontes(raiz)
        limite = self.max_linhas
        while True:
            fatias = dividir_em_fatias(fontes, limite)
            try:
                ocs: list[Ocorrencia] = []
                for i, arqs in enumerate(fatias):
                    ocs.extend(self._analisar_fatia(raiz, arqs, saida / f"fatia_{i:02d}"))
                break
            except TrialExcedido:
                limite = int(limite * 0.8)
                if limite < 500:
                    raise
        for old in saida.glob("fatia_*"):
            if int(old.name.split("_")[1]) >= len(fatias):
                shutil.rmtree(old)
        escrever_json(saida / "fatias.json", {"max_linhas": limite, "modo": "fatiado", "fatias": fatias})
        return Relatorio(ocs, len(fatias))

    def analisar_texto(self, texto: str, arquivo_rel: str, saida: Path, fatias_json: Path) -> Relatorio:
        """Reanalisa o projeto com `arquivo_rel` substituido por `texto` (modo fatiado: so a fatia do arquivo).

        Nao toca na copia de trabalho: no modo completo usa o espelho do projeto original (acessivel ao DPy.exe),
        troca so esse arquivo e o restaura em seguida.
        """
        original = self.cfg.pasta_original(self.projeto)
        if self.modo == "completo":
            if self.windows:
                if not self.espelho.exists():
                    shutil.copytree(original, self.espelho, ignore=_IGNORAR)
                alvo = self.espelho / arquivo_rel
                try:
                    alvo.write_text(texto, encoding="utf-8", newline="")
                    self._rodar(self.espelho, saida)
                finally:
                    shutil.copyfile(original / arquivo_rel, alvo)
                return Relatorio(parsear_relatorio(saida, self.espelho), 1)
            entrada = self.tmp / "completo"
            if entrada.exists():
                shutil.rmtree(entrada)
            shutil.copytree(original, entrada, ignore=_IGNORAR)
            (entrada / arquivo_rel).write_text(texto, encoding="utf-8", newline="")
            self._rodar(entrada, saida)
            return Relatorio(parsear_relatorio(saida, entrada), 1)
        info = json.loads(fatias_json.read_text(encoding="utf-8"))
        for arqs in info["fatias"]:
            if arquivo_rel in arqs:
                return Relatorio(self._analisar_fatia(original, arqs, saida, (arquivo_rel, texto)), 1)
        raise KeyError(f"{arquivo_rel} nao pertence a nenhuma fatia")

    def analisar_arquivo_unico(self, texto: str, arquivo_rel: str, saida: Path) -> Relatorio:
        """DPy so sobre este arquivo (rapido). Valido para smells de IMPLEMENTACAO (locais ao arquivo):
        a equivalencia com a analise do projeto inteiro e conferida em `validar-dpy-arquivo`."""
        entrada = self.espelho.parent / "_unico" / self.projeto
        if entrada.exists():
            shutil.rmtree(entrada)
        entrada.mkdir(parents=True)
        (entrada / Path(arquivo_rel).name).write_text(texto, encoding="utf-8", newline="")
        self._rodar(entrada, saida)
        ocs = parsear_relatorio(saida, entrada)
        for o in ocs:
            o.arquivo = arquivo_rel
        return Relatorio(ocs, 1)
