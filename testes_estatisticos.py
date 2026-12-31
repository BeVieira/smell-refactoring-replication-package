"""Testes estatisticos do TCC. Uso: python testes_estatisticos.py <pasta resultados> <pasta de saida>
Unidade de analise: o caso (120). Alfa = 0,05; Holm dentro de cada familia de comparacoes."""
import sys, itertools as it
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.contingency_tables import cochrans_q, mcnemar
from statsmodels.stats.multitest import multipletests
R, S = sys.argv[1], sys.argv[2]
e = pd.read_csv(f"{R}/execucoes.csv")
e["modelo"] = e.modelo.map(lambda m: "Mistral" if m.startswith("mistral") else "CodeGemma" if m.startswith("codegemma") else "Qwen")
e["estrategia"] = e.estrategia.map({"generico": "Genérica", "especifico": "Específica", "few_shot": "Few-shot"})
e["tipo"] = e.case_id.str.split("-").str[-2]
e["elim"] = (e.classificacao_final == "total").astype(int)
# falha de sintaxe e tempo limite contam como nao preservado (pares completos nos 120 casos)
e["pres"] = ((e.comportamento_preservado.astype(str) == "True") & (e.classificacao_final != "falha")).astype(int)
e["conj"] = e.elim * e.pres
M = ["Mistral", "CodeGemma", "Qwen"]; X = ["Genérica", "Específica", "Few-shot"]
assert len(e) == 1080 and e.groupby(["modelo", "estrategia"]).case_id.nunique().eq(120).all()
holm = lambda p: multipletests(p, method="holm")[1]
def rb(d):  # correlacao bisserial por postos pareada
    d = d[d != 0]; r = stats.rankdata(abs(d)); return (r[d > 0].sum() - r[d < 0].sum()) / r.sum()
out = []
print("== Geral")
for v in ["elim", "pres", "conj"]:
    w = e.pivot(index="case_id", columns=["modelo", "estrategia"], values=v)
    q = cochrans_q(w.values); print(v, f"Cochran Q(8)={q.statistic:.1f} p={q.pvalue:.2e}")
for v in ["tempo_total", "tokens_total"]:
    w = e.pivot(index="case_id", columns=["modelo", "estrategia"], values=v)
    f = stats.friedmanchisquare(*w.values.T); print(v, f"Friedman(8)={f.statistic:.1f} p={f.pvalue:.2e} W={f.statistic/(120*8):.2f}")
print("== Agregado por caso (Friedman; Wilcoxon + Holm)")
for v in ["elim", "pres", "conj", "tempo_total", "tokens_total"]:
    for fat, N in (("modelo", M), ("estrategia", X)):
        w = e.groupby(["case_id", fat])[v].mean().unstack()
        f = stats.friedmanchisquare(*[w[n] for n in N])
        L = []
        for a, b in it.combinations(N, 2):
            d = (w[a] - w[b]).round(9).values
            L.append([v, fat, a, b, w[a].mean(), w[b].mean(), d.mean(), stats.wilcoxon(d, zero_method="wilcox", correction=False, method="approx").pvalue, rb(d)])
        for l, h in zip(L, holm([l[7] for l in L])): out.append(l + [h, f.statistic, f.pvalue])
A = pd.DataFrame(out, columns="medida fator a b media_a media_b dif p r p_holm friedman p_friedman".split()); A.to_csv(f"{S}/agregado.csv", index=False)
print(A.round(4).to_string())
print("== McNemar dentro de cada combinacao (Holm nas 18 por medida)")
B = []
for v in ["elim", "pres", "conj"]:
    w = e.pivot(index="case_id", columns=["modelo", "estrategia"], values=v); L = []
    for s in X:
        for a, b in it.combinations(M, 2): L.append((s, a, b, w[a, s], w[b, s]))
    for m in M:
        for a, b in it.combinations(X, 2): L.append((m, a, b, w[m, a], w[m, b]))
    P = []
    for g, a, b, x, y in L:
        n10 = int(((x == 1) & (y == 0)).sum()); n01 = int(((x == 0) & (y == 1)).sum())
        P.append([v, g, a, b, 100 * x.mean(), 100 * y.mean(), n10, n01, mcnemar([[0, n10], [n01, 0]], exact=True).pvalue])
    for l, h in zip(P, holm([l[8] for l in P])): B.append(l + [h])
B = pd.DataFrame(B, columns="medida dentro_de a b pct_a pct_b so_a so_b p p_holm".split()); B.to_csv(f"{S}/mcnemar.csv", index=False)
print(B.round(4).to_string())
print("== Tipo de smell")
c = e.groupby(["case_id", "tipo"])[["elim", "pres", "conj"]].mean().reset_index()
for v in ["elim", "pres", "conj"]:
    g = {k: x[v].values for k, x in c.groupby("tipo")}
    k = stats.kruskal(*g.values()); eps = (k.statistic - 3) / (120 - 4); print(v, f"Kruskal(3)={k.statistic:.1f} p={k.pvalue:.2e} eps2={eps:.2f}")
    L = []
    for a, b in it.combinations(g, 2):
        u = stats.mannwhitneyu(g[a], g[b]); L.append([a, b, u.pvalue, 2 * u.statistic / len(g[a]) / len(g[b]) - 1])
    for l, h in zip(L, holm([l[2] for l in L])): print("  ", l[0], l[1], f"p_holm={h:.4f} delta={l[3]:.2f}")
print("== Eliminacao x preservacao, dentro do mesmo caso")
t = e[(e.classificacao_final != "falha")]
for nome, u in (("todos", t), *((m, t[t.modelo == m]) for m in M), *((k, t[t.tipo == k]) for k in sorted(t.tipo.unique()))):
    z = u.groupby(["case_id", "elim"]).pres.mean().unstack().dropna(); d = (z[1] - z[0]).values
    if (d != 0).sum() > 5: print(nome, len(z), f"com={z[1].mean():.3f} sem={z[0].mean():.3f} p={stats.wilcoxon(d,method='approx').pvalue:.4f} r={rb(d):.2f}")
print("== Sensibilidade: preservacao so entre testadas")
for fat, N in (("modelo", M), ("estrategia", X)):
    w = t.groupby(["case_id", fat]).pres.mean().unstack().dropna(); L = [(a, b, stats.wilcoxon(w[a] - w[b], method="approx").pvalue) for a, b in it.combinations(N, 2)]
    print(len(w), [(a, b, round(h, 4)) for (a, b, _), h in zip(L, holm([l[2] for l in L]))])
