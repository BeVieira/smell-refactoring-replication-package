"""Etapas 2 e 3: refatoracao guiada, verificacao de smells (RQ1/RQ2), testes (RQ3) e custo (RQ4).

Cada tentativa grava brutos/<case>/<modelo>/<estrategia>/t<n>/resultado.json de forma atomica; cada execucao
concluida grava execucao.json. Os CSVs sao regenerados a partir desses arquivos (retomavel, sem corromper).
"""
from __future__ import annotations

import ast
import difflib
import hashlib
import json
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import ambiente_info
from .ambientes import CopiaTrabalho
from .dpy import Detector, Ocorrencia
from .ollama import Ollama
from .preparacao import carregar_casos, dir_base, dir_dpy
from .prompts import Prompts
from .respostas import extrair_bloco
from .smells import (classificar, formatar_metricas, formatar_novos, formatar_relatorio, novos_smells,
                     ocorrencias_na_regiao)
from .testes import carregar_cobertura, comparar, parsear_junit, rodar_suite
from .unidades import assinatura_preservada, parse_bloco, substituir, unidade_de_linhas
from .util import escrever_atomico, escrever_csv, escrever_json, ler_json, normalizar_modelo, sha256_texto

COL_TENTATIVAS = ["case_id", "modelo", "estrategia", "tentativa", "status", "classificacao",
                  "n_ocorrencias_alvo_antes", "n_ocorrencias_alvo_depois", "novos_smells", "assinatura_alterada",
                  "contexto_truncado", "retentativa_por_sintaxe", "resposta_truncada", "tokens_entrada",
                  "tokens_saida", "total_duration", "load_duration", "prompt_eval_duration", "eval_duration",
                  "tempo_parede_s", "hash_prompt", "modelo_digest", "dpy_modo", "erro"]
COL_EXECUCOES = ["case_id", "modelo", "estrategia", "classificacao_1a_tentativa", "classificacao_final",
                 "tentativas_usadas", "tentativa_da_eliminacao_total", "comportamento_preservado",
                 "testes_aprovados", "testes_falhos", "testes_erro", "testes_regredidos", "cobertura_unidade",
                 "tokens_total", "tempo_total", "testes_status", "testes_duracao_s", "testes_origem"]


def dir_exec(cfg, case_id, modelo, estrategia) -> Path:
    return cfg.resultados_dir / "brutos" / case_id / normalizar_modelo(modelo) / estrategia


def _fmt_dur(s: float) -> str:
    s = int(s)
    return f"{s // 3600}h{(s % 3600) // 60:02d}m" if s >= 3600 else f"{s // 60}m{s % 60:02d}s"


class Executor:
    def __init__(self, cfg, projetos, modelos, estrategias, limite_casos=None, dry_run=False, log=lambda m: print(m, flush=True)):
        self.cfg, self.projetos, self.modelos, self.estrategias = cfg, projetos, modelos, estrategias
        self.limite, self.dry_run, self.log = limite_casos, dry_run, log
        self.k = int(cfg["k_tentativas"])
        self.prompts = Prompts(cfg.prompts_dir)
        self.ollama = Ollama(cfg["ollama"], cfg["semente"])
        self.casos = carregar_casos(cfg, projetos, limite_casos)
        self._cache: dict[str, dict] = {}
        self._ctx: dict[str, int] = {}
        self._trava = threading.Lock()  # tabelas e log (o worker de testes roda em outra thread)
        self._pool = ThreadPoolExecutor(max_workers=1)  # testes: um por vez, em paralelo com o LLM/DPy
        self._fila = threading.Semaphore(6)  # limita execucoes aguardando teste
        self._erros: list[BaseException] = []

    # ------------------------------------------------------------ dados por projeto
    def _proj(self, p: str) -> dict:
        if p not in self._cache:
            ocs = [Ocorrencia(**o) for o in ler_json(dir_dpy(self.cfg, p) / "ocorrencias.json")["ocorrencias"]]
            base_junit = dir_base(self.cfg, p) / "junit.xml"
            self._cache[p] = {
                "ocs": ocs, "copia": None if self.dry_run else CopiaTrabalho(self.cfg, p),
                "detector": Detector(self.cfg, p),
                "base": parsear_junit(base_junit) if base_junit.exists() else None,
                "hash_base": hashlib.sha256(base_junit.read_bytes()).hexdigest()[:16] if base_junit.exists() else "",
            }
        return self._cache[p]

    def _ctx_modelo(self, modelo: str) -> int:
        if modelo not in self._ctx:
            self._ctx[modelo] = self.ollama.contexto_modelo(modelo) or self.cfg["ollama"]["num_ctx"]
        return self._ctx[modelo]

    # ------------------------------------------------------------ uma tentativa
    def _tentar(self, caso: dict, modelo: str, estrategia: str, n: int, estado: dict, d: Path, digest: str) -> dict:
        cfg = self.cfg
        proj = self._proj(caso["projeto"])
        arq = caso["arquivo"]
        orig = (cfg.pasta_original(caso["projeto"]) / arq).read_text(encoding="utf-8")
        unid = unidade_de_linhas(orig, caso["linha_ini"], caso["linha_fim"], caso["nome_qualificado"],
                                 caso["unidade_tipo"])
        reg = {"case_id": caso["case_id"], "modelo": modelo, "estrategia": estrategia, "tentativa": n,
               "status": "", "classificacao": "falha", "n_ocorrencias_alvo_antes": "", "n_ocorrencias_alvo_depois": "",
               "novos_smells": "", "assinatura_alterada": "", "contexto_truncado": "", "resposta_truncada": "",
               "retentativa_por_sintaxe": bool(estado.get("por_sintaxe")), "modelo_digest": digest, "erro": "",
               "arquivo_valido": False}
        # --- prompt
        if n == 1:
            ocs_alvo = self._alvo_original(caso, orig, unid, proj)
            met = formatar_metricas(ocs_alvo[0]) if ocs_alvo else "- (no metrics)"
            prompt = self.prompts.primeira_tentativa(estrategia, unid.codigo, caso["tipo_smell"], met)
        else:
            prompt = self.prompts.nova_tentativa(estado["codigo"], estado["relatorio"])
        d.mkdir(parents=True, exist_ok=True)
        escrever_atomico(d / "prompt.txt", prompt)
        reg["hash_prompt"] = sha256_texto(prompt)
        # --- LLM
        r = self.ollama.gerar(modelo, prompt)
        escrever_atomico(d / "resposta.txt", r.texto)
        reg.update(tokens_entrada=r.prompt_eval_count, tokens_saida=r.eval_count, total_duration=r.total_duration,
                   load_duration=r.load_duration, prompt_eval_duration=r.prompt_eval_duration,
                   eval_duration=r.eval_duration, tempo_parede_s=round(r.tempo_parede_s, 3))
        reg["estado_proxima"] = {k: v for k, v in estado.items() if k != "por_sintaxe"}
        if r.status != "ok":
            reg.update(status="timeout" if r.status == "timeout" else "erro_api", erro=r.erro)
            return reg
        # Ollama: se o prompt excede o contexto efetivo (min(num_ctx, contexto nativo do modelo)), ele e cortado para
        # ~metade (ctx/2 + 3 tokens; medido: 4099 para ctx 8192). Tambem sinaliza prompt colado no limite.
        o = self.cfg["ollama"]
        ctx = min(o["num_ctx"], self._ctx_modelo(modelo))
        pe = r.prompt_eval_count or 0
        reg["contexto_truncado"] = bool(pe >= o["limiar_contexto_truncado"] * ctx or abs(pe - (ctx // 2 + 3)) <= 8)
        reg["resposta_truncada"] = r.done_reason == "length"
        # --- extracao e parse
        bloco = extrair_bloco(r.texto)
        erro = None
        arvore = None
        if bloco is None:
            erro = "resposta vazia"
        else:
            try:
                arvore = parse_bloco(bloco)
            except SyntaxError as e:
                erro = f"SyntaxError: {e.msg} (linha {e.lineno})"
        if erro:
            reg.update(status="falha_sintaxe", erro=erro)
            reg["estado_proxima"] = {"codigo": estado["codigo"], "relatorio": erro, "por_sintaxe": True}
            return reg
        escrever_atomico(d / "codigo_extraido.py", bloco)
        reg["assinatura_alterada"] = not assinatura_preservada(arvore, unid)
        # --- aplicacao em copia isolada
        novo, ini, fim = substituir(orig, unid, bloco)
        aplicado = "".join(novo.splitlines(keepends=True)[ini - 1 : fim])
        escrever_atomico(d / "bloco_aplicado.py", aplicado)
        escrever_atomico(d / "diff.patch", "".join(difflib.unified_diff(
            orig.splitlines(keepends=True), novo.splitlines(keepends=True), f"a/{arq}", f"b/{arq}")))
        try:
            ast.parse(novo)
        except SyntaxError as e:
            erro = f"SyntaxError no arquivo: {e.msg} (linha {e.lineno})"
            reg.update(status="falha_sintaxe_arquivo", erro=erro)
            reg["estado_proxima"] = {"codigo": estado["codigo"], "relatorio": erro, "por_sintaxe": True}
            return reg
        reg["arquivo_valido"] = True
        # --- DPy na copia refatorada
        try:
            if self._pode_arquivo_unico(caso, arvore):
                rel = proj["detector"].analisar_arquivo_unico(novo, arq, d / "dpy")
                reg["dpy_modo"] = "arquivo_unico"
            else:
                # a copia de trabalho nao e tocada aqui: o DPy usa o espelho (so troca o arquivo e restaura)
                rel = proj["detector"].analisar_texto(novo, arq, d / "dpy",
                                                      dir_dpy(self.cfg, caso["projeto"]) / "fatias.json")
                reg["dpy_modo"] = "projeto_inteiro" if proj["detector"].modo == "completo" else "projeto_fatiado"
        except Exception as e:  # noqa: BLE001
            reg.update(status="erro_dpy", erro=repr(e)[:500])
            return reg
        antes_reg = ocorrencias_na_regiao(orig, proj["ocs"], arq, unid.linha_ini, unid.linha_fim)
        depois_reg = ocorrencias_na_regiao(novo, rel.ocorrencias, arq, ini, fim)
        alvo = caso["tipo_smell"]
        a = sum(1 for o in antes_reg if o.tipo == alvo)
        dp = [o for o in depois_reg if o.tipo == alvo]
        reg.update(status="ok", n_ocorrencias_alvo_antes=a, n_ocorrencias_alvo_depois=len(dp),
                   classificacao=classificar(a, len(dp)),
                   novos_smells=formatar_novos(novos_smells(antes_reg, depois_reg)))
        reg["estado_proxima"] = {"codigo": aplicado, "relatorio": formatar_relatorio(dp)}
        return reg

    def _pode_arquivo_unico(self, caso: dict, arvore: ast.AST) -> bool:
        """DPy so no arquivo: apenas casos de implementacao (validado) cujo bloco nao cria classes
        (classes novas poderiam ter smells de design, que dependem do projeto inteiro)."""
        if not self.cfg["dpy"].get("verificacao_arquivo_unico"):
            return False
        if caso["nivel"] != "implementacao":
            return False
        return not any(isinstance(n, ast.ClassDef) for n in ast.walk(arvore))

    def _alvo_original(self, caso, orig, unid, proj):
        ocs = ocorrencias_na_regiao(orig, proj["ocs"], caso["arquivo"], unid.linha_ini, unid.linha_fim)
        return [o for o in ocs if o.tipo == caso["tipo_smell"]]

    # ------------------------------------------------------------ uma execucao (caso, modelo, estrategia)
    def _executar_um(self, caso: dict, modelo: str, estrategia: str, digest: str) -> dict:
        cfg = self.cfg
        de = dir_exec(cfg, caso["case_id"], modelo, estrategia)
        estado = {"codigo": None, "relatorio": None}
        orig = (cfg.pasta_original(caso["projeto"]) / caso["arquivo"]).read_text(encoding="utf-8")
        unid = unidade_de_linhas(orig, caso["linha_ini"], caso["linha_fim"], caso["nome_qualificado"],
                                 caso["unidade_tipo"])
        estado["codigo"] = unid.codigo
        regs = []
        for n in range(1, self.k + 1):
            dt_ = de / f"t{n}"
            rj = dt_ / "resultado.json"
            if rj.exists():
                reg = ler_json(rj)
            else:
                self.log(f"    tentativa {n}/{self.k} ...")
                reg = self._tentar(caso, modelo, estrategia, n, estado, dt_, digest)
                escrever_json(rj, reg)
            regs.append(reg)
            estado = reg["estado_proxima"]
            if reg["classificacao"] == "total":
                break
        final = regs[-1]
        resultado = {"case_id": caso["case_id"], "modelo": modelo, "estrategia": estrategia,
                     "classificacao_1a_tentativa": regs[0]["classificacao"],
                     "classificacao_final": final["classificacao"], "tentativas_usadas": len(regs),
                     "tentativa_da_eliminacao_total": next((r["tentativa"] for r in regs if r["classificacao"] == "total"), ""),
                     "tokens_total": sum((r["tokens_entrada"] or 0) + (r["tokens_saida"] or 0) for r in regs),
                     "tempo_total": round(sum(r["tempo_parede_s"] or 0 for r in regs), 3),
                     "comportamento_preservado": "NA", "testes_aprovados": "", "testes_falhos": "", "testes_erro": "",
                     "testes_regredidos": "", "testes_status": "", "testes_duracao_s": "", "lista_regredidos": [],
                     "cobertura_unidade": caso["cobertura"]}
        if final.get("arquivo_valido"):
            self._fila.acquire()  # no maximo 6 execucoes aguardando testes
            fut = self._pool.submit(self._finalizar, caso, orig, unid, final, de, len(regs), resultado)
            fut.add_done_callback(self._ao_terminar)
        else:
            escrever_json(de / "execucao.json", resultado)
        return resultado

    def _ao_terminar(self, fut) -> None:
        self._fila.release()
        if fut.exception() is not None:
            self._erros.append(fut.exception())

    def _finalizar(self, caso, orig, unid, final, de: Path, n: int, resultado: dict) -> None:
        """Roda no worker: testes da ultima tentativa, grava execucao.json e as tabelas."""
        resultado.update(self._testar(caso, orig, unid, final, de / f"t{n}"))
        escrever_json(de / "execucao.json", resultado)
        with self._trava:
            gerar_tabelas(self.cfg)
            self.log(f"    [testes] {caso['case_id']} | {resultado['modelo']} | {resultado['estrategia']}: "
                     f"comportamento={resultado['comportamento_preservado']} ({resultado['testes_origem']}, "
                     f"{resultado['testes_duracao_s']}s)")

    def _testar(self, caso, orig, unid, final, dt_: Path) -> dict:
        """Suite do projeto na copia refatorada, so na ultima tentativa.

        Atalhos (documentados em DECISOES_otimizacao.md): codigo final identico ao original -> resultado = linha de
        base; mesmo arquivo final ja testado (cache por hash, incluindo o hash da linha de base) -> reaproveita.
        """
        proj = self._proj(caso["projeto"])
        copia = proj["copia"]
        bloco = (dt_ / "bloco_aplicado.py").read_text(encoding="utf-8")
        novo, _, _ = substituir(orig, unid, bloco)
        base = proj["base"]
        if base is None:
            return {"testes_status": "sem_linha_base", "testes_origem": "", "testes_duracao_s": ""}
        if novo == orig:
            c = comparar(base, dict(base))
            return {**self._campos(c), "testes_status": "ok", "testes_duracao_s": 0, "testes_origem": "identico_original"}
        chave = hashlib.sha256(
            (caso["projeto"] + "\0" + caso["arquivo"] + "\0" + novo + "\0" + proj["hash_base"]).encode()).hexdigest()
        cache = self.cfg.resultados_dir / "cache_testes" / f"{chave}.json"
        if cache.exists():
            return {**ler_json(cache), "testes_origem": "cache"}
        try:
            copia.aplicar(caso["arquivo"], novo)
            r = rodar_suite(self.cfg, caso["projeto"], dt_ / "junit.xml", None, timeout_s=self._timeout_suite(caso["projeto"]),
                            log_saida=dt_ / "pytest.log")
        finally:
            copia.restaurar(caso["arquivo"])
        out = {"testes_status": r.status, "testes_duracao_s": round(r.duracao_s, 1), "testes_origem": "executado"}
        if r.status == "timeout":
            # suite travada/estourou o limite: o codigo refatorado alterou o comportamento (ex.: laco infinito)
            out.update(comportamento_preservado=False, testes_regredidos="", lista_regredidos=[])
            return out
        if r.status != "ok":
            return out  # sem junit: comportamento_preservado = NA
        out.update(self._campos(comparar(base, parsear_junit(r.junit))))
        escrever_json(cache, {k: v for k, v in out.items() if k != "testes_origem"})
        return out

    def _timeout_suite(self, projeto: str) -> int:
        """max(minimo, fator x duracao da suite na linha de base), limitado pelo teto de cfg['testes']['timeout_s']."""
        t = self.cfg["testes"]
        dur = 0.0
        arq = self.cfg.resultados_dir / "linha_base" / projeto / "tempo.json"
        if arq.exists():
            dur = float(ler_json(arq).get("duracao_s") or 0)
        return int(min(t["timeout_s"], max(t.get("timeout_min_s", 300), t.get("timeout_fator", 10) * dur)))

    @staticmethod
    def _campos(c) -> dict:
        return {"comportamento_preservado": c.comportamento_preservado, "testes_aprovados": c.aprovados,
                "testes_falhos": c.falhos, "testes_erro": c.erros, "testes_regredidos": len(c.regredidos),
                "lista_regredidos": c.regredidos[:200]}

    # ------------------------------------------------------------ laco principal
    def rodar(self) -> int:
        cfg = self.cfg
        faltam = []
        if "few_shot" in self.estrategias:
            faltam = self.prompts.tipos_sem_exemplos(sorted({c["tipo_smell"] for c in self.casos}))
        if faltam and not self.dry_run:
            self.log("RECUSADO: estrategia few_shot sem exemplos validos para os tipos:\n  - " + "\n  - ".join(
                f"{t}  ({self.prompts.arquivo_exemplos(t).name})" for t in faltam))
            self.log("Preencha prompts/exemplos_few_shot/<Tipo>.md (remova o marcador PREENCHER_EXEMPLO) "
                     "ou rode sem few_shot (--estrategias generico,especifico).")
            return 2
        if faltam:
            self.log(f"AVISO (dry-run): few_shot sem exemplos para {faltam}")
        if self.dry_run:
            return self._dry_run()
        for p in self.projetos:  # cria as copias de trabalho (restaura pendencias) antes de qualquer worker
            self._proj(p)
        ambiente_info.atualizar(cfg, self.ollama)
        digests = {m: self.ollama.digest_de(m) for m in self.modelos}
        sem = [m for m, d in digests.items() if d is None]
        if sem:
            self.log(f"Modelos ausentes no Ollama: {sem}")
            return 2
        plano = [(m, e, c) for m in self.modelos for e in self.estrategias for c in self.casos]
        pend = [t for t in plano if not (dir_exec(cfg, t[2]["case_id"], t[0], t[1]) / "execucao.json").exists()]
        self.log(f"{len(plano)} execucoes planejadas, {len(plano) - len(pend)} ja concluidas, {len(pend)} pendentes")
        t0, feitas, anterior = time.monotonic(), 0, None
        for i, (m, e, c) in enumerate(pend, 1):
            if anterior is not None and anterior != m:
                self.ollama.descarregar(anterior)  # um modelo por vez
            anterior = m
            eta = (time.monotonic() - t0) / feitas * (len(pend) - feitas) if feitas else 0
            self.log(f"[{i}/{len(pend)}] caso {c['case_id']} | {m} | {e}" + (f" | ETA {_fmt_dur(eta)}" if feitas else ""))
            res = self._executar_um(c, m, e, digests[m])
            feitas += 1
            self.log(f"    -> {res['classificacao_1a_tentativa']} / final {res['classificacao_final']} em "
                     f"{res['tentativas_usadas']} tent.")
            if self._erros:
                break
        if anterior:
            self.ollama.descarregar(anterior)
        self._pool.shutdown(wait=True)  # aguarda os testes pendentes
        if self._erros:
            raise self._erros[0]
        ambiente_info.atualizar(cfg, self.ollama, finalizar=True)
        gerar_tabelas(cfg)
        return 0

    def _dry_run(self) -> int:
        cfg = self.cfg
        saida = cfg.resultados_dir / "dry_run"
        n = 0
        for c in self.casos:
            proj = self._proj(c["projeto"])
            orig = (cfg.pasta_original(c["projeto"]) / c["arquivo"]).read_text(encoding="utf-8")
            unid = unidade_de_linhas(orig, c["linha_ini"], c["linha_fim"], c["nome_qualificado"], c["unidade_tipo"])
            alvo = self._alvo_original(c, orig, unid, proj)
            met = formatar_metricas(alvo[0]) if alvo else "- (no metrics)"
            for e in self.estrategias:
                if e == "few_shot" and not self.prompts.exemplos_validos(c["tipo_smell"]):
                    continue
                p = self.prompts.primeira_tentativa(e, unid.codigo, c["tipo_smell"], met)
                escrever_atomico(saida / c["case_id"] / f"{e}.txt", p)
                n += 1
        self.log(f"dry-run: {n} prompts em {saida}")
        return 0


# ============================================================ tabelas e resumo

def gerar_tabelas(cfg) -> None:
    """Regenera tentativas.csv e execucoes.csv a partir dos arquivos brutos (escrita atomica)."""
    casos = ler_json(cfg.resultados_dir / "casos.json") if (cfg.resultados_dir / "casos.json").exists() else []
    tent, exec_ = [], []
    for m in cfg["modelos"]:
        for e in cfg["estrategias"]:
            for c in casos:
                de = dir_exec(cfg, c["case_id"], m, e)
                for n in range(1, int(cfg["k_tentativas"]) + 1):
                    rj = de / f"t{n}" / "resultado.json"
                    if rj.exists():
                        tent.append(ler_json(rj))
                ej = de / "execucao.json"
                if ej.exists():
                    exec_.append(ler_json(ej))
    escrever_csv(cfg.resultados_dir / "tentativas.csv", COL_TENTATIVAS, tent)
    escrever_csv(cfg.resultados_dir / "execucoes.csv", COL_EXECUCOES, exec_)


def imprimir_resumo(cfg) -> None:
    import csv
    from collections import Counter, defaultdict

    f = cfg.resultados_dir / "execucoes.csv"
    if not f.exists():
        print("sem execucoes.csv")
        return
    linhas = list(csv.DictReader(open(f, encoding="utf-8")))
    print(f"{len(linhas)} execucoes concluidas\n")
    por: dict[tuple, list] = defaultdict(list)
    for l in linhas:
        por[(l["modelo"], l["estrategia"])].append(l)
    print(f"{'modelo':24} {'estrategia':11} {'n':>3} {'total_1a':>8} {'total_fin':>9} {'preserv.':>8} {'tent.med':>8} {'tokens':>8} {'tempo_s':>8}")
    for (m, e), ls in sorted(por.items()):
        n = len(ls)
        t1 = sum(l["classificacao_1a_tentativa"] == "total" for l in ls)
        tf = sum(l["classificacao_final"] == "total" for l in ls)
        pr = Counter(l["comportamento_preservado"] for l in ls)
        print(f"{m:24} {e:11} {n:>3} {t1:>8} {tf:>9} {pr.get('True', 0):>3}/{n:<4} "
              f"{sum(int(l['tentativas_usadas']) for l in ls) / n:>8.2f} "
              f"{sum(int(l['tokens_total'] or 0) for l in ls) / n:>8.0f} {sum(float(l['tempo_total'] or 0) for l in ls) / n:>8.1f}")
