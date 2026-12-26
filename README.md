# Coleta de dados do TCC: refatoração de *smells* Python com LLMs locais

Pipeline que (1) detecta *smells* com o DPy, (2) seleciona casos, (3) pede a refatoração a modelos do Ollama,
(4) reverifica com o DPy, (5) roda a suíte de testes do projeto e (6) grava tudo em CSV. Tudo roda **no WSL**
(Ubuntu, Python 3.12, `uv`, Ollama); os quatro projetos originais **nunca são modificados**.

> **DPy e licença.** O DPy roda em modo **`completo`** (projeto inteiro) com licença acadêmica. A licença está
> registrada no **Windows** (`DPy.exe register <chave>`); o binário Linux não consegue registrá-la no WSL (não
> coleta informações da máquina). Por isso o pipeline chama o `DPy.exe` pelo WSL (interoperabilidade). O modo
> `fatiado` (versão trial, < 10 mil linhas) continua disponível em `config.yaml`, mas é só para quem não tem licença;
> resultados nesse modo são provisórios.

## Instalação

```bash
# no WSL, dentro de TCC/coleta
uv venv --python 3.12 ~/tcc_work/pipeline_venv
uv pip install --python ~/tcc_work/pipeline_venv/bin/python -r requirements.txt   # pyyaml, pytest
# DPy.exe (Windows) em /mnt/c/Users/<voce>/tcc_dpy/DPy.exe, com a licenca registrada no Windows; ou exporte DPY_PATH
PY=~/tcc_work/pipeline_venv/bin/python
$PY -m coleta ambientes                          # copia de trabalho + venv (uv, Python 3.12) por projeto
$PY -m pytest                                    # testes do proprio pipeline (sem Ollama)
```

Os projetos ficam em `../projetos/` (configurável). A cópia de trabalho de cada projeto e seu venv ficam em
`~/tcc_work/` (ext4 do WSL, muito mais rápido que `/mnt/c`), com instalação editável apontando para a cópia.

## Uso

```bash
$PY -m coleta preparar                     # linha de base (testes+cobertura), DPy original, selecao -> casos.csv
$PY -m coleta executar --dry-run           # monta os prompts da 1a tentativa em resultados/dry_run/
$PY -m coleta executar --limite-casos 1    # PILOTO: 1 caso por projeto x 4 modelos x 3 estrategias
$PY -m coleta executar                     # execucao completa (retomavel: rode de novo apos interrupcao)
$PY -m coleta resumo                       # regenera CSVs e imprime tabela por modelo x estrategia
```

Opções de `executar`/`resumo`: `--projetos`, `--modelos`, `--estrategias` (listas separadas por vírgula),
`--limite-casos N`. `preparar` aceita `--projetos`, `--pular-testes`, `--refazer`.
A estratégia `few_shot` **é recusada** (com a lista dos tipos que faltam) se algum `prompts/exemplos_few_shot/<Tipo>.md`
estiver ausente ou ainda contiver o marcador `PREENCHER_EXEMPLO`.

Retomada: cada tentativa grava `resultado.json` de forma atômica e cada execução `execucao.json`; ao reiniciar,
o que já existe é pulado. Os CSVs são regenerados a partir desses arquivos (nunca ficam corrompidos).

## Formato do DPy (versão 1.7.8)

`DPy analyze -i <dir> -o <saida> -f json` grava em `<saida>/`: `<proj>_implementation_smells.json`,
`<proj>_design_smells.json`, `<proj>_arch_smells.json` (não usado), `<proj>_function_metrics.json`,
`<proj>_class_module_metrics.json` e um log. Campos:

| Arquivo | Campos |
|---|---|
| implementation_smells | Project, Package, Module, Class, Smell, Method, Line no, File, Description |
| design_smells | Project, Package, Module, Smell, Class, Line no (pode ser `0`), File, Description |
| function_metrics | Package, Module, Class, Method, LOC, CC, PC (sem `File`/linha) |
| class_module_metrics | Package, Module, Class, LOC, WMC, NOM, NOPM, NOF, NOPF, LCOM, Fan-In, Fan-Out, DIT, File |

`Line no` às vezes é um intervalo (`"20 - 47"`): usa-se o início. As métricas de uma ocorrência de implementação
vêm de `function_metrics` (chave Package/Module/Class/Method; em caso de homônimos, a primeira); as de design vêm de
`class_module_metrics` (arquivo + classe). O texto de `Description` também entra em `{metricas}`.

## Estrutura de resultados

Ver a seção 7 do enunciado. Além dela: `casos.json` (casos com todos os campos, usado pelo `executar`),
`ranking_tipos.csv` (contagem de *smells* por tipo e projeto, sem testes), `dpy/original/<proj>/` (relatório bruto,
`ocorrencias.json` já parseado e `fatias.json`), `linha_base/<proj>/` (`junit.xml`, `coverage.json`, `pytest.log`,
`tempo.json`) e `dry_run/`. Em `brutos/.../t<n>/` há também `resultado.json`, `bloco_aplicado.py` e `pytest.log`.

## Colunas dos CSVs

**casos.csv**: `case_id` (`<projeto>-<TipoCamelCase>-<nn>`), `projeto`, `tipo_smell`, `nivel`
(`implementacao`/`design`), `arquivo` (relativo ao projeto), `nome_qualificado` (`Classe.metodo`, `funcao`, `Classe`),
`linha_ini`/`linha_fim` (incluem decoradores), `metricas_originais` (JSON), `cobertura`
(`coberta`/`nao_coberta`/`desconhecida`, da linha de base), `n_ocorrencias_alvo` (ocorrências do tipo mapeadas para a unidade),
`unidade_tipo`.

**casos_descartados.csv**: ocorrências sem unidade (linha fora de função/método, classe não encontrada...) com `motivo`.

**tentativas.csv** (1 linha por tentativa, todas): `status` ∈ `ok`, `falha_sintaxe`, `falha_sintaxe_arquivo`, `timeout`,
`erro_api`, `erro_dpy`; `classificacao` ∈ `total`/`parcial`/`nenhuma`/`falha` (`falha` = não verificada, conta como não
eliminada); `n_ocorrencias_alvo_antes/depois` (na unidade original / na região substituída, incluindo auxiliares);
`novos_smells` (`tipo:qtd;...`, tipos inexistentes na unidade original); `assinatura_alterada` (a unidade não está no bloco
devolvido **ou** a lista de argumentos mudou); `contexto_truncado` (o Ollama corta o prompt para ~metade do contexto efetivo quando o excede, p. ex. 4099 tokens para 8192; marca-se se `prompt_eval_count >= 0,95·ctx` ou `≈ ctx/2+3`, com `ctx = min(num_ctx, contexto nativo do modelo)`; o `codegemma:7b` tem contexto nativo de 8192);
`retentativa_por_sintaxe` (a tentativa anterior falhou de sintaxe); `resposta_truncada` (`done_reason=length`);
`tokens_entrada`/`tokens_saida` (`prompt_eval_count`/`eval_count`); `total_duration`, `load_duration`,
`prompt_eval_duration`, `eval_duration` (ns, do Ollama); `tempo_parede_s` (da chamada); `hash_prompt` (SHA-256, 16 hex);
`modelo_digest`; `erro`.

**execucoes.csv** (1 linha por caso × modelo × estratégia): `classificacao_1a_tentativa`, `classificacao_final`,
`tentativas_usadas`, `tentativa_da_eliminacao_total` (vazio se nunca), `comportamento_preservado`
(`True`/`False`/`NA`), `testes_aprovados/falhos/erro` (da execução final), `testes_regredidos` (quantidade; a lista está em
`execucao.json`), `cobertura_unidade`, `tokens_total` (entrada+saída de todas as tentativas), `tempo_total` (soma do
`tempo_parede_s` das chamadas, em s), `testes_status` (`ok`/`timeout`/`sem_junit`), `testes_duracao_s`.

## Decisões não previstas no enunciado

1. **Localização e execução.** Projetos em `../projetos/` (não na raiz). Tudo roda no WSL; cópias de trabalho e venvs em `~/tcc_work/`.
2. **DPy completo via `DPy.exe`.** Cada análise recebe o projeto inteiro (testes incluídos; eles só são
   excluídos da contagem e da seleção). A verificação de cada tentativa usa um **espelho** do projeto original em
   `/mnt/c/Users/<voce>/tcc_dpy/espelho/<proj>` (o `DPy.exe` precisa de um caminho acessível ao Windows): só o arquivo
   refatorado é trocado e depois restaurado. Caminhos `C:\...` dos relatórios são convertidos para `/mnt/c/...`.
   (O modo `fatiado` agrupa arquivos por diretório em fatias de até `max_linhas_fatia`; só para o trial.)
3. **Custo.** Cada reanálise do projeto inteiro leva ~6-10 s (o DPy não aceita subconjunto sem perder smells de design).
4. **Um caso por (tipo, unidade).** Várias ocorrências do mesmo tipo na mesma unidade viram um só caso (contagem em
   `n_ocorrencias_alvo`); o tipo mais frequente é contado por ocorrência. O sorteio usa uma `random.Random(semente)` nova por (projeto, tipo)
   sobre a lista ordenada por (arquivo, linha); a numeração `nn` segue a ordem por arquivo/linha dos sorteados.
5. **Arquivos de teste** (`tests/`, `test/`, `test_*.py`, `*_test.py`) fora da contagem e da seleção.
6. **Região comparável.** "Mesma unidade" = linhas da unidade original (antes) e linhas do bloco substituído
   (depois, incluindo auxiliares novas). Ocorrências são atribuídas à região pela unidade AST em que caem
   (função mais interna para implementação; `ClassDef` por nome para design). Novos *smells* consideram implementação e design.
7. **Nome qualificado** de funções aninhadas: `Classe.metodo.interna`.
8. **Indentação:** o código é enviado ao modelo com a indentação original; na volta o bloco é reindentado (se já estiver
   na indentação original, não é alterado). Linhas menos indentadas (conteúdo de strings multilinha) recebem a indentação extra.
   Imports devolvidos dentro do bloco ficam no ponto da unidade.
9. **Tentativas falhas.** Timeout/erro de API/DPy: `classificacao=falha`; a próxima tentativa reusa o mesmo estado
   (código e relatório). Falha de sintaxe: `{relatorio_dpy}` = mensagem do *parser* e `{codigo}` = última tentativa válida
   (ou o original), com `retentativa_por_sintaxe=true` na tentativa seguinte (vale também para `falha_sintaxe_arquivo`).
10. **Testes.** `-p no:cacheprovider`, `PYTHONDONTWRITEBYTECODE=1`; `regredido` inclui teste que passava e sumiu da execução
    (ex.: erro de coleta). `comportamento_preservado = True` exige zero regredidos e zero falhos/erro novos. Se a suíte
    der *timeout* ou não gerar JUnit: `NA` (com `testes_status`). Test id = `classname::name`.
    A suíte **não** é isolada da rede (os testes que precisam de rede já estão na linha de base).
11. **Cobertura:** `pytest-cov` (`--cov=.`, ou `--cov=scrapling`), lida de `coverage.json`; arquivo ausente = `nao_coberta`.
    Casos em pacotes que a suíte não exercita (ex.: `markitdown-ocr`) saem `nao_coberta`.
12. **Ollama:** `/api/generate`; `num_predict=4096` (limite de saída para evitar geração infinita; excedê-lo marca `resposta_truncada`);
    `num_ctx=16384`; `keep_alive=30m`; `timeout_s=600`; `seed = semente`.
13. **Prompts em inglês** (os modelos de código são treinados majoritariamente em inglês e a literatura de LLMs para
    código usa instruções em inglês; os rótulos do `{metricas}`/`{relatorio_dpy}` também). `{metricas}` = descrição da
    ocorrência do DPy + métricas da unidade; `{relatorio_dpy}` = smells-alvo remanescentes na região, com descrição e
    métricas. Descrições dos smells: `prompts/descricoes_smells.yaml`. Comentários, logs e README seguem em português.
14. **Exemplos few-shot** escritos por Claude por delegação do autor: 2 exemplos sintéticos por tipo (fora dos quatro
    projetos), pares "código de entrada -> código refatorado" no mesmo formato de resposta exigido, com unidades de
    forma diversa (função/método/classe). Arquivos em CamelCase (`LongStatement.md`); comentários `<!-- -->` são
    removidos do prompt. Para trocar por exemplos próprios, edite os `.md` (o marcador `PREENCHER_EXEMPLO` bloqueia o few_shot).
15. **Unidades grandes.** Casos de classe inteira (ex.: Deficient encapsulation, até ~500 LOC) podem passar de
    `num_ctx=16384`; nesses casos a tentativa sai com `contexto_truncado=true` (o experimento registra, não corrige).
16. **Modelo excluido: `deepseek-coder-v2:16b`.** Removido de `modelos` apos o piloto (nenhuma eliminacao de smell,
    devolucao praticamente identica ao codigo original em todas as tentativas, inclusive com `num_ctx=16384`).
    A matriz fica 3 modelos x 3 estrategias = 9 combinacoes (ate 1.080 execucoes). Justificativa e dados em
    `JUSTIFICATIVA_exclusao_deepseek.md`; os brutos do piloto estao em `resultados/_piloto_num_ctx8192/`.
17. **Otimizacoes pos-piloto** (testes com xdist, testes/DPy em paralelo ao LLM, DPy em arquivo unico validado, cache de
    testes, filtro de 150 linhas): ver `DECISOES_otimizacao.md`. Novas colunas: `tentativas.csv:dpy_modo`
    (`arquivo_unico`/`projeto_inteiro`), `execucoes.csv:testes_origem` (`executado`/`cache`/`identico_original`).
    Novo comando: `python -m coleta validar-dpy-arquivo`. A linha de base roda duas vezes (sem cobertura para os
    resultados por teste; com cobertura so para `coverage.json`).
