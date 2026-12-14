"""Reproduz a análise da entrega, registra a execução e gera o relatório final."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
import uuid
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = ROOT.parent
DATASET = PROJECT_ROOT / "csv" / "ai_student_impact_dataset.csv"
REPORT = ROOT / "RELATORIO_FINAL_PROJETO_DOE.md"
FACTORS = ["A", "B", "C"]
YATES = [
    (-1, -1, -1),
    (1, -1, -1),
    (-1, 1, -1),
    (1, 1, -1),
    (-1, -1, 1),
    (1, -1, 1),
    (-1, 1, 1),
    (1, 1, 1),
]
YATES_LABELS = dict(zip(YATES, ["(1)", "a", "b", "ab", "c", "ac", "bc", "abc"]))
PACKAGES = ["numpy", "pandas", "scipy", "statsmodels", "matplotlib", "seaborn"]

PIPELINE: list[tuple[str, str]] = [
    ("executar_analise.py", "AED: qualidade, estatísticas e gráficos iniciais (figuras 01-10)."),
    ("estratificacao_delta_gpa.py", "Estratificação descritiva do Delta GPA (figuras 11-15)."),
    ("analise_stem_por_ano.py", "Análise complementar STEM por ano (figuras 16-20)."),
    ("analise_pdf_projeto_fatorial.py", "Distribuições e viabilidade das células fatoriais (figuras 21-28)."),
    ("analise_variancia_amplitude.py", "Variâncias e amplitudes por tratamento (figuras 29-30)."),
    ("analise_covariancia_correlacao.py", "Covariâncias e correlações entre fatores e resposta (figuras 31-34)."),
    ("gerar_graficos_correlacao_fatores.py", "Associações dos fatores com a resposta (figuras 35-37)."),
    ("gerar_graficos_pares_e_interacao.py", "Associações entre fatores e interação exploratória (figuras 38-41)."),
    ("analise_outliers_fatores.py", "Valores extremos e sua influência descritiva (figuras 42-46)."),
    ("executar_projeto_fatorial_2k_r10.py", "Análise fatorial exploratória com 10 observações por célula."),
    ("executar_projeto_fatorial_2k_r30.py", "Análise fatorial exploratória com 30 observações por célula."),
    ("executar_projeto_fatorial_2k_r50.py", "Análise fatorial exploratória com 50 observações por célula."),
    ("executar_projeto_fatorial_2k_r70.py", "Análise fatorial exploratória principal com 70 observações por célula."),
    ("auditar_comparacao_r30_r50.py", "Auditoria das amostras e comparação dos resultados fatoriais."),
    ("executar_bootstrap_r70.py", "Incerteza dos efeitos por bootstrap estratificado nas células."),
    ("executar_anova_kw_posthoc_bootstrap_r70.py", "Comparações globais e pós-hoc dos oito grupos."),
    ("executar_alocacao_variacao_r70_bootstrap.py", "Partição da variação e incerteza por bootstrap."),
    ("executar_ancova_e_rsm_r70.py", "Modelos complementares com covariáveis e superfície de resposta."),
    ("executar_complementos_v2_r70.py", "Interação A x C em análise complementar."),
    ("executar_blocagem_estabilidade_decisao_r70.py", "Blocos naturais, efeitos ajustados e estabilidade."),
    ("gerar_diagnosticos_residuos_blocagem_r70.py", "Resíduos por ajuste, combinação e ordem de processamento; ordem experimental indisponível."),
    ("gerar_figuras_relatorio_legenda_abaixo.py", "Figuras diagramadas para o relatório final em LaTeX."),
]


def now_utc() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def package_versions() -> dict[str, str]:
    versions: dict[str, str] = {}
    for package in PACKAGES:
        versions[package] = metadata.version(package)
    return versions


def validate_source(path: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    if not path.is_file():
        raise FileNotFoundError(f"Base de dados não encontrada: {path}")

    data = pd.read_csv(path)
    required = {
        "Student_ID",
        "Major_Category",
        "Year_of_Study",
        "Pre_Semester_GPA",
        "Post_Semester_GPA",
        "Traditional_Study_Hours",
        "Weekly_GenAI_Hours",
        "Anxiety_Level_During_Exams",
        "Primary_Use_Case",
    }
    missing = sorted(required - set(data.columns))
    if missing:
        raise ValueError(f"Colunas obrigatórias ausentes na base: {missing}")
    if data["Student_ID"].isna().any() or data["Student_ID"].duplicated().any():
        raise ValueError("Student_ID deve estar preenchido e ser único na base.")

    cohort = data.loc[
        data["Major_Category"].eq("STEM") & data["Year_of_Study"].eq("Junior")
    ].copy()
    if cohort.empty:
        raise ValueError("A base não contém estudantes STEM do ano Junior.")
    if cohort[list(required)].isna().any().any():
        raise ValueError("Há valores ausentes nas variáveis necessárias à análise.")
    return data, cohort


def build_observation_register(
    sample: pd.DataFrame,
    run_id: str,
    source_sha256: str,
) -> pd.DataFrame:
    """Registra unidades observadas sem atribuir a elas uma ordem experimental inexistente."""
    required = {"Student_ID", "GPA_Delta", *FACTORS}
    missing = sorted(required - set(sample.columns))
    if missing:
        raise ValueError(f"Colunas ausentes na amostra fatorial: {missing}")
    if sample["Student_ID"].isna().any() or sample["Student_ID"].duplicated().any():
        raise ValueError("A amostra fatorial contém Student_ID ausente ou repetido.")
    if not sample[FACTORS].isin([-1, 1]).all().all():
        raise ValueError("Os fatores A, B e C devem usar codificação -1/+1.")

    counts = sample.groupby(FACTORS, dropna=False).size()
    observed_cells = set(counts.index.tolist())
    if observed_cells != set(YATES):
        raise ValueError("A amostra não contém exatamente as oito combinações 2^3.")
    if len(set(counts.tolist())) != 1:
        raise ValueError("A amostra não possui o mesmo número de observações por célula.")

    registered = sample.copy().reset_index(drop=True)
    registered.insert(0, "pipeline_run_id", run_id)
    registered.insert(1, "observation_record_id", np.arange(1, len(registered) + 1))
    registered["source_sample_record_order"] = np.arange(1, len(registered) + 1)
    registered["analysis_processing_order"] = np.arange(1, len(registered) + 1)
    registered["treatment_yates"] = [
        YATES_LABELS[tuple(values)]
        for values in registered[FACTORS].itertuples(index=False, name=None)
    ]
    registered["sample_record_index_within_cell"] = (
        registered.groupby(FACTORS, sort=False).cumcount() + 1
    )
    registered["experiment_execution_order"] = pd.Series(
        pd.NA, index=registered.index, dtype="Int64"
    )
    registered["execution_order_status"] = "not_recorded_in_source"
    registered["source_dataset_sha256"] = source_sha256
    return registered


def markdown_table(headers: list[str], rows: list[list[str]]) -> str:
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    lines.extend("| " + " | ".join(row) + " |" for row in rows)
    return "\n".join(lines)


def fmt(value: Any, digits: int = 4) -> str:
    if isinstance(value, (float, np.floating)):
        return f"{float(value):.{digits}f}".replace(".", ",")
    return str(value)


def write_final_report(
    run_id: str,
    source: pd.DataFrame,
    cohort: pd.DataFrame,
    source_sha256: str,
) -> None:
    results_path = ROOT / "projeto_fatorial_2k_r70_resultados.json"
    blocks_path = ROOT / "tabela_blocagem_modelos_r70.csv"
    diagnostics_path = ROOT / "tabela_diagnosticos_residuos_blocagem_r70.csv"
    for path in (results_path, blocks_path, diagnostics_path):
        if not path.is_file():
            raise FileNotFoundError(f"Resultado necessário ao relatório não encontrado: {path}")

    with results_path.open(encoding="utf-8") as result_file:
        results = json.load(result_file)
    block_models = pd.read_csv(blocks_path)
    diagnostics = pd.read_csv(diagnostics_path).iloc[0]

    response = cohort["Post_Semester_GPA"] - cohort["Pre_Semester_GPA"]
    cohort = cohort.assign(GPA_Delta=response)
    factor_columns = {
        "A": "Traditional_Study_Hours",
        "B": "Weekly_GenAI_Hours",
        "C": "Anxiety_Level_During_Exams",
    }
    medians = results["limiares_medianas"]
    factor_descriptions = {
        "A": ("Estudo tradicional (h/sem)", "A_Traditional_Study_Hours"),
        "B": ("Uso de GenAI (h/sem)", "B_Weekly_GenAI_Hours"),
        "C": ("Ansiedade em exames (1-10)", "C_Anxiety_Level_During_Exams"),
    }
    factor_rows = []
    for factor, (label, key) in factor_descriptions.items():
        median = float(medians[key])
        factor_rows.append(
            [
                factor,
                label,
                f"(-) < {fmt(median, 2)}",
                f"(+) >= {fmt(median, 2)}",
                fmt(median, 2),
            ]
        )

    descriptive_rows = []
    for label, series in [
        ("GPA pré", cohort["Pre_Semester_GPA"]),
        ("GPA pós", cohort["Post_Semester_GPA"]),
        ("Delta GPA", cohort["GPA_Delta"]),
        *[
            (factor_descriptions[factor][0], cohort[column])
            for factor, column in factor_columns.items()
        ],
    ]:
        descriptive_rows.append(
            [
                label,
                str(int(series.count())),
                fmt(series.mean()),
                fmt(series.std()),
                fmt(series.median()),
                fmt(series.quantile(0.25)),
                fmt(series.quantile(0.75)),
            ]
        )

    treatment_rows = []
    for treatment in results["treatments_table"]:
        treatment_rows.append(
            [
                treatment["treatment_yates"],
                treatment["A_study"],
                treatment["B_genai"],
                treatment["C_anxiety"],
                str(treatment["n_observations"]),
                fmt(treatment["mean_Y"]),
                fmt(treatment["std_s"]),
            ]
        )

    effect_rows = []
    for effect in results["anova_table"]:
        pvalue = float(effect["p-valor"])
        p_text = "< 0,001" if pvalue < 0.001 else fmt(pvalue, 4)
        effect_rows.append(
            [
                effect["Fonte de Variação"],
                fmt(effect["Efeito Estimado"]),
                f"[{fmt(effect['IC 95% Inferior'])}; {fmt(effect['IC 95% Superior'])}]",
                fmt(effect["F Calculado"], 3),
                p_text,
            ]
        )

    block_rows = []
    for _, row in block_models.iterrows():
        block_rows.append(
            [
                str(row["Modelo"]),
                f"{fmt(row['R2_pct'], 2)}%",
                fmt(row["MS_erro"], 6),
            ]
        )

    model_p = float(results["p_modelo"])
    model_p_text = "< 0,001" if model_p < 0.001 else f"= {fmt(model_p, 4)}"
    steps = markdown_table(
        ["Etapa", "Apuração"],
        [[f"{i:02d}. `{filename}`", description] for i, (filename, description) in enumerate(PIPELINE, 1)],
    )
    source_count = f"{len(source):,}".replace(",", ".")
    cohort_count = f"{len(cohort):,}".replace(",", ".")
    report = f"""# Relatório do Projeto DoE — análise reproduzível e registro de execução

**Título:** Associação entre estudo tradicional, uso de GenAI, ansiedade e variação do GPA  
**Autor:** Wagner Tironi Pinto  
**Orientador:** Carlos Henrique Gomes Ferreira  
**Execução do pipeline:** `{run_id}`  
**Base:** `{DATASET.name}` · SHA-256 `{source_sha256}`  
**Data/hora UTC:** {now_utc()}

## Resumo

Este relatório reproduz a análise da base pública *AI Impact on Students*, com foco na coorte STEM/Júnior. A resposta é `GPA_Delta = Post_Semester_GPA - Pre_Semester_GPA`; três variáveis observadas foram dicotomizadas pelas medianas e cruzadas em oito células. A análise fatorial, a comparação por blocos naturais e os diagnósticos são exploratórios: a base é observacional, não há intervenção aleatorizada nem ordem original de execução registrada. Portanto, os estudantes das células não podem ser apresentados como réplicas independentes de um experimento controlado, e os resultados não demonstram causalidade. O pipeline registra a origem dos dados e a execução computacional, preservando a lacuna da ordem experimental em vez de preenchê-la artificialmente.

## 1. Introdução

### Contexto, problema e objetivo

O uso de IA generativa no ensino superior suscita a questão de como estudo tradicional, intensidade de uso de GenAI e ansiedade em exames se associam à mudança do desempenho acadêmico. O objetivo é caracterizar essas associações na coorte STEM/Júnior e avaliar efeitos principais e interações em uma classificação fatorial 2³, além de investigar a variação entre casos de uso da IA.

### Hipótese geral definida a priori

Espera-se que maior tempo de estudo tradicional esteja associado a maior Delta GPA; o uso de GenAI pode apresentar associação adicional, enquanto ansiedade mais alta pode reduzir ou modificar a associação do estudo com a resposta. Esta hipótese orienta a análise; não é uma conclusão da AED. Como os fatores não foram atribuídos experimentalmente, sua avaliação permanece associativa.

## 2. Análise Exploratória dos Dados (AED)

A AED é descritiva e precede a análise fatorial. A base contém **{source_count}** registros; a coorte STEM/Júnior contém **{cohort_count}** observações. Nesta etapa não se atribui interpretação causal nem se usa a significância do modelo fatorial como conclusão exploratória.

{markdown_table(["Variável", "n", "Média", "DP", "Mediana", "Q1", "Q3"], descriptive_rows)}

### Figuras exploratórias

![Distribuição da resposta Delta GPA](figures/03_distribuicao_delta_gpa.png)

![Distribuição do GPA pré e pós](figures/02_densidade_pre_vs_post_gpa.png)

![Correlação entre variáveis](figures/01_matriz_correlacao.png)

As figuras 01–20 e as tabelas descritivas são reproduzidas pelo programa único. Distribuições assimétricas, observações extremas e limitações de cobertura devem ser consideradas no planejamento; a AED não substitui os testes dos efeitos fatoriais.

## 3. Materiais e Métodos

### Fonte, unidade observacional e ambiente

A base está identificada no projeto como *AI Impact on Students*, publicada no Kaggle por Lavesh Jadon: <https://www.kaggle.com/datasets/laveshjadon/ai-impact-on-students>. A versão/data de obtenção e a referência primária do conjunto não estão registradas junto ao CSV local; devem ser confirmadas antes da submissão final. O arquivo utilizado nesta execução é identificado pelo SHA-256 acima.

A unidade observacional é um estudante distinto (`Student_ID`); cada registro agrega medidas observadas, não uma execução de tratamento atribuída pelo pesquisador. Ambiente desta execução: Python {platform.python_version()}, sistema {platform.platform()}, processadores disponíveis {os.cpu_count()}. Versões: {", ".join(f"{name} {version}" for name, version in package_versions().items())}.

### Resposta, fatores, níveis e combinações

**Resposta:** `GPA_Delta = Post_Semester_GPA - Pre_Semester_GPA`.

{markdown_table(["Fator", "Variável e unidade", "Nível baixo (-)", "Nível alto (+)", "Corte (mediana)"], factor_rows)}

{markdown_table(["Yates", "A", "B", "C", "n", "Média Delta GPA", "DP"], treatment_rows)}

O cruzamento observado contém 2³ = 8 combinações. As amostras de r=10, 30, 50 e 70 são subamostras sem reposição dentro das células, com tamanho amostral por célula; não são novas execuções independentes do fenômeno. A semente usada na seleção histórica é 123. A auditoria verifica especificamente a sobreposição entre as amostras r=30 e r=50. A ordem de Yates serve para apresentar os tratamentos, não é uma ordem de execução.

### Condições, aleatorização, blocagem e registro

Os níveis A/B/C são características registradas na base e não condições controladas pelo estudo. Não houve alocação aleatória dos estudantes aos níveis e não há registro da sequência de execução experimental. `Primary_Use_Case` é usado como bloco natural observacional; não foi criado como bloco experimental. As células possuem cobertura observacional, mas a distribuição por bloco pode ser desbalanceada.

O arquivo [registro das observações e resíduos](execucoes/{run_id}/registro_observacoes_fatoriais.csv) liga cada estudante, célula/Yates, ordem de processamento da análise, resposta ajustada e resíduo. `analysis_processing_order` registra a ordem das linhas do CSV efetivamente processadas; `experiment_execution_order` fica vazio porque a fonte não contém ordem de execução experimental. O manifesto [manifesto da execução](execucoes/{run_id}/manifest.json) registra hash da base, versões do ambiente, etapas, horários e códigos de saída. Esses registros tornam a análise repetível e auditável, mas não convertem dados observacionais em ensaios aleatorizados.

### Análise estatística

São calculados os contrastes fatoriais e ANOVA de oito grupos; intervalos de confiança e testes são apresentados com os resultados. A análise por blocos ajusta diferenças entre `Primary_Use_Case`; covariáveis e RSM são extensões. Os gráficos de resíduos e testes de pressupostos avaliam o ajuste, mas não compensam a ausência de aleatorização ou independência experimental. A ordem das linhas do CSV não é interpretada como ordem de execução.

## 4. Resultados Experimentais — análise exploratória das células

Na amostra de **{results['N_total']}** estudantes, a média geral observada de Delta GPA é **{fmt(results['media_global_Y'])}**. O ajuste fatorial dos oito grupos tem F={fmt(results['f_modelo'], 4)}, p{model_p_text}, R²={fmt(results['r_squared_percent'], 2)}% e MSE={fmt(results['ms_erro'], 6)}. Esses valores descrevem contrastes entre grupos observados, e não efeitos causais de tratamentos randomizados.

{markdown_table(["Termo", "Efeito (unid. Delta GPA)", "IC 95%", "F", "p-valor"], effect_rows)}

![Efeitos principais e intervalos](figures/64_fatorial_r70_efeitos_principais.png)

![Interação estudo x ansiedade](figures/85_fatorial_r70_interacao_a_vs_c.png)

### Blocagem natural e resíduos

{markdown_table(["Modelo", "R²", "MSE residual"], block_rows)}

Foram observados {int(diagnostics["Blocos"])} blocos naturais e {int(diagnostics["Combinacoes_fatoriais"])} combinações. A redução de MSE ao adicionar blocos é uma comparação de ajuste associativo; não deve ser interpretada como benefício causal de uma blocagem experimental.

![Resíduos versus valores ajustados](figures/94_residuos_vs_ajustados_blocagem_r70.png)

![Resíduos por combinação](figures/95_residuos_por_combinacao_fatorial_blocagem_r70.png)

![Q-Q dos resíduos](figures/96_qq_residuos_blocagem_r70.png)

![Resíduos pela ordem de processamento do CSV — não é a ordem de execução experimental](figures/97_residuos_ordem_registros_blocagem_r70.png)

![Variação entre blocos](figures/98_variacao_entre_blocos_tratamentos_r70.png)

![Diagnósticos de resíduos em painel 2x2, com ordem experimental explicitamente indisponível](figures/99_painel_diagnosticos_residuos_r70.png)

![Inspeção visual da variação dos resíduos por ajuste e combinação](figures/100_painel_homoscedasticidade_residuos_r70.png)

Diagnósticos calculados: Shapiro-Wilk W={fmt(diagnostics["Shapiro_W"], 4)}, p={fmt(diagnostics["Shapiro_p"], 6)}; Levene p={fmt(diagnostics["Levene_residuos_por_tratamento_p"], 6)}; Breusch-Pagan p={fmt(diagnostics["Breusch_Pagan_vs_ajustado_p"], 6)}. O Shapiro-Wilk indica desvio detectável de normalidade; Levene e Breusch-Pagan não mostram evidência clara de heterocedasticidade nos níveis usuais. A ordem do CSV está agrupada por célula, não permite testar autocorrelação temporal.

## 5. Caracterização e análises finais

O pipeline inclui comparações de modelos com covariáveis, ANCOVA, RSM, bootstrap, testes não paramétricos e análises de sensibilidade por bloco. São extensões exploratórias sobre a mesma base; não representam validação externa nem uma aplicação final causal. Arquivos de resultados e gráficos estão catalogados ao fim deste relatório.

## 6. Discussão e avaliação da hipótese

Os contrastes observados e o modelo com covariáveis ajudam a avaliar se a hipótese associativa é compatível com os dados. Diferenças estimadas, intervalos e testes devem ser lidos em conjunto e com atenção à multiplicidade e aos pressupostos. A associação positiva de um grupo com alto estudo tradicional, por exemplo, não demonstra que atribuir mais horas de estudo causaria a mudança observada.

### Limitações e requisitos experimentais ainda não atendidos

1. A fonte é observacional: fatores não foram manipulados, e ansiedade não deve ser induzida para formar um tratamento.
2. O arquivo não tem número, horário, semente por unidade experimental ou ordem real de execução.
3. Selecionar estudantes distintos em cada célula e repetir a análise com novas sementes não equivale automaticamente a replicar execuções independentes de um experimento.
4. As subamostras usam uma semente fixa; a comparação entre tamanhos não deve ser descrita como replicação de experimentos. A auditoria documenta a sobreposição r=30/r=50.
5. A versão e a referência primária da base devem ser confirmadas. O relatório MD não substitui o formato LaTeX/PDF solicitado no guia do projeto.

Para afirmar atendimento ao requisito 2^k r com r>=10 replicações independentes, é necessário definir fatores manipuláveis/éticos e protocolo compatível com o objetivo, registrar a nova execução de cada combinação, sementes/divisões independentes quando aplicável, ordem aleatorizada, falhas e resposta produzida. Não preencher esses campos retroativamente com a ordem das linhas do CSV.

## 7. Conclusões e trabalhos futuros

O programa unifica a reprodução das etapas, gera tabelas/figuras e mantém um manifesto e registro por execução computacional. Os dados permitem descrever e comparar oito grupos observacionais, mas não sustentam a afirmação de que houve experimento controlado com r=70 réplicas independentes. Próximos passos: validar a procedência/versionamento da base, decidir com o docente se a análise observacional atende ao escopo, planejar eventual experimento com fatores efetivamente controláveis e completar o relatório final no modelo LaTeX/PDF.

## 8. Matriz de atendimento às entregas do guia

{markdown_table(
    ["Entrega/critério", "Status nesta versão"],
    [
        ["Entrega 1 — contexto, problema, objetivo e hipótese", "Documentados; hipótese apresentada separadamente da AED."],
        ["Entrega 1 — fatores, níveis, resposta, fonte e ambiente", "Documentados; faltam confirmar versão e referência primária da base."],
        ["Entrega 1 — estrutura, aleatorização e 2^k r com r>=10 independentes", "Parcial/não atendido: há classificação observacional; não há atribuição nem ordem aleatorizada."],
        ["Entrega 1 — AED descritiva e visualizações", "Incluída separadamente; figuras reproduzidas pelo pipeline."],
        ["Entrega 2 — viabilidade e resultados fatoriais preliminares", "Resultados e incerteza calculados como análise associativa; viabilidade de experimento real não demonstrada."],
        ["Entrega 2 — efeitos, interações, IC, significância e hipótese", "Apresentados; interpretação limitada pela natureza observacional."],
        ["Entrega 2 — ajustes planejados", "Incluídos na seção de limitações e próximos passos."],
        ["Entrega final — resumo, introdução, AED, métodos, resultados, discussão e conclusão", "Seções presentes neste relatório MD."],
        ["Entrega final — aplicação final e formato de submissão", "Aplicações estatísticas exploratórias presentes; LaTeX/PDF final ainda requer revisão/conversão."],
    ],
)}

## 9. Reprodução e saídas

Executar na raiz do repositório, com as dependências já instaladas:

```bash
.venv/bin/python nova_entrega/executar_experimento_completo.py
```

O programa apresenta uma mensagem por etapa, interrompe e registra a falha se algum comando retornar erro, salva o manifesto em `execucoes/{run_id}/manifest.json`, o registro de observações em `execucoes/{run_id}/registro_observacoes_fatoriais.csv` e atualiza este relatório após o término. O relatório final em PDF ainda deve ser produzido/revisado conforme o template da disciplina.

### Sequência automatizada

{steps}

### Figuras de análise

""" + "\n".join(
        f"- [figures/{path.name}](figures/{path.name})"
        for path in sorted((ROOT / "figures").glob("*.png"))
    )
    report += """

## 10. Referências

- Ferreira, C. H. G. *Aula 4 — Descrição do Projeto*. Material da disciplina PCC170, 2026.
  [PDF](../Material%20Alunos%20DoE%202026-2/Aula%204%20-%20Descri%C3%A7%C3%A3o%20do%20Projeto.pdf).
- Ferreira, C. H. G. *Aula 7 — Projetos Fatoriais*. Material da disciplina PCC170, 2026.
  [PDF](../Material%20Alunos%20DoE%202026-2/Aula%207%20-%20Projetos%20Fatoriais.pdf).
- Jadon, L. *AI Impact on Students*. Kaggle.
  <https://www.kaggle.com/datasets/laveshjadon/ai-impact-on-students>.
"""
    REPORT.write_text(report, encoding="utf-8")


def save_manifest(path: Path, manifest: dict[str, Any]) -> None:
    path.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False, default=str) + "\n",
        encoding="utf-8",
    )


def run_pipeline(dataset: Path = DATASET) -> Path:
    source, cohort = validate_source(dataset)
    source_sha256 = sha256_file(dataset)
    run_id = uuid.uuid4().hex
    run_dir = ROOT / "execucoes" / run_id
    run_dir.mkdir(parents=True, exist_ok=False)
    manifest_path = run_dir / "manifest.json"
    manifest: dict[str, Any] = {
        "pipeline_run_id": run_id,
        "status": "running",
        "started_at_utc": now_utc(),
        "finished_at_utc": None,
        "source_dataset": str(dataset),
        "source_dataset_sha256": source_sha256,
        "execution_scope": "reproducao_de_analise_observacional",
        "experimental_run_order_available": False,
        "analysis_processing_order_definition": (
            "1-based CSV row order consumed by the analysis; not experimental run order"
        ),
        "sampling_seed_documented_in_existing_scripts": 123,
        "bootstrap_seed_documented_in_existing_scripts": 42,
        "python": sys.version,
        "platform": platform.platform(),
        "cpu_count": os.cpu_count(),
        "package_versions": package_versions(),
        "steps": [],
    }
    save_manifest(manifest_path, manifest)

    try:
        for index, (filename, description) in enumerate(PIPELINE, 1):
            script = ROOT / filename
            if not script.is_file():
                raise FileNotFoundError(f"Etapa {index} não encontrada: {script}")
            step: dict[str, Any] = {
                "index": index,
                "script": filename,
                "description": description,
                "status": "running",
                "started_at_utc": now_utc(),
            }
            manifest["steps"].append(step)
            save_manifest(manifest_path, manifest)
            print(f"\n[{index:02d}/{len(PIPELINE):02d}] {description}", flush=True)

            environment = os.environ.copy()
            environment.setdefault("MPLCONFIGDIR", "/tmp/mplconfig")
            completed = subprocess.run(
                [sys.executable, str(script)],
                cwd=ROOT,
                env=environment,
                check=False,
            )
            step["return_code"] = completed.returncode
            step["finished_at_utc"] = now_utc()
            step["status"] = "completed" if completed.returncode == 0 else "failed"
            save_manifest(manifest_path, manifest)
            if completed.returncode != 0:
                raise subprocess.CalledProcessError(completed.returncode, [sys.executable, str(script)])

            if filename == "executar_projeto_fatorial_2k_r70.py":
                sample_path = ROOT / "amostra_experimental_560_alunos.csv"
                if not sample_path.is_file():
                    raise FileNotFoundError(f"A amostra r=70 não foi gerada: {sample_path}")
                sample = pd.read_csv(sample_path)
                observation_register = build_observation_register(
                    sample, run_id, source_sha256
                )
                register_path = run_dir / "registro_observacoes_fatoriais.csv"
                observation_register.to_csv(register_path, index=False)
                manifest["observation_register"] = str(register_path)
                manifest["observation_count"] = len(observation_register)
                manifest["observations_per_factorial_cell"] = int(
                    observation_register.groupby(FACTORS).size().iloc[0]
                )
                manifest["experiment_run_order_column"] = (
                    "empty; the source dataset has no experimental run-order record"
                )
                save_manifest(manifest_path, manifest)

            if filename == "gerar_diagnosticos_residuos_blocagem_r70.py":
                residual_path = ROOT / "registro_residuos_analise_r70.csv"
                register_path = run_dir / "registro_observacoes_fatoriais.csv"
                if not residual_path.is_file() or not register_path.is_file():
                    raise FileNotFoundError("Registro de resíduos ou observações ausente.")
                registered = pd.read_csv(register_path)
                residual_records = pd.read_csv(residual_path)
                residual_columns = [
                    "Student_ID",
                    "analysis_processing_order",
                    "Valor_Ajustado",
                    "Residuo",
                    "Residuo_Padronizado",
                ]
                missing_residual_columns = sorted(
                    set(residual_columns) - set(residual_records.columns)
                )
                if missing_residual_columns:
                    raise ValueError(
                        f"Colunas ausentes no registro de resíduos: {missing_residual_columns}"
                    )
                registered = registered.merge(
                    residual_records[residual_columns],
                    on=["Student_ID", "analysis_processing_order"],
                    how="left",
                    validate="one_to_one",
                )
                if registered["Residuo"].isna().any():
                    raise ValueError("Há observações sem resíduo correspondente.")
                registered.to_csv(register_path, index=False)
                manifest["residual_model"] = (
                    "factorial 2^3 + natural Primary_Use_Case blocks + 4 covariates"
                )
                manifest["residual_record_count"] = len(residual_records)
                save_manifest(manifest_path, manifest)

        manifest["status"] = "completed"
        manifest["finished_at_utc"] = now_utc()
        save_manifest(manifest_path, manifest)
        write_final_report(run_id, source, cohort, source_sha256)
        manifest["final_report"] = str(REPORT)
        save_manifest(manifest_path, manifest)
        print(f"\nRelatório final gerado: {REPORT}")
        print(f"Registro/manifesto desta execução: {run_dir}")
        return REPORT
    except Exception as error:
        manifest["status"] = "failed"
        manifest["finished_at_utc"] = now_utc()
        manifest["error"] = f"{type(error).__name__}: {error}"
        save_manifest(manifest_path, manifest)
        raise


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Executa em sequência as análises, gráficos e relatório DoE."
    )
    parser.add_argument(
        "--dataset",
        type=Path,
        default=DATASET,
        help=f"CSV de origem (padrão: {DATASET})",
    )
    args = parser.parse_args()
    run_pipeline(args.dataset.resolve())


if __name__ == "__main__":
    main()
