"""Gera diagnosticos de residuos para o fatorial 2^3 com blocos naturais."""

import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/mplconfig")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats
import statsmodels.api as sm
from statsmodels.formula.api import ols
from statsmodels.nonparametric.smoothers_lowess import lowess
from statsmodels.stats.diagnostic import het_breuschpagan


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "amostra_experimental_560_alunos.csv"
FIGURES = ROOT / "figures"
FIGURES.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid", font_scale=1.0)

factor_columns = ["A", "B", "F_C"]
required_columns = [
    "Student_ID",
    "GPA_Delta",
    "Primary_Use_Case",
    *factor_columns,
]

df = pd.read_csv(DATA).rename(columns={"C": "F_C"}).reset_index(drop=True)
missing_columns = sorted(set(required_columns) - set(df.columns))
if missing_columns:
    raise ValueError(f"Colunas ausentes na amostra experimental: {missing_columns}")
if df[required_columns].isna().any().any():
    raise ValueError("A amostra contém valores ausentes nas variáveis do modelo.")
if df["Student_ID"].duplicated().any():
    raise ValueError("Student_ID duplicado na amostra de resíduos.")
if not set(df["A"].unique()) <= {-1, 1} or not set(df["B"].unique()) <= {-1, 1}:
    raise ValueError("Os fatores A e B devem estar codificados como -1/+1.")
if not set(df["F_C"].unique()) <= {-1, 1}:
    raise ValueError("O fator C deve estar codificado como -1/+1.")

expected_combinations = {
    (a, b, c)
    for a in (-1, 1)
    for b in (-1, 1)
    for c in (-1, 1)
}
observed_combinations = set(
    df[factor_columns].drop_duplicates().itertuples(index=False, name=None)
)
if observed_combinations != expected_combinations:
    raise ValueError("A amostra não contém as oito combinações do arranjo 2^3.")

block_coverage = df.groupby("Primary_Use_Case")[factor_columns].apply(
    lambda block: len(block.drop_duplicates())
)
if not block_coverage.eq(8).all():
    raise ValueError("Há blocos sem cobertura completa das oito combinações fatoriais.")

factorial_formula = "A * B * F_C"
baseline = ols(f"GPA_Delta ~ {factorial_formula}", data=df).fit()
blocked = ols(
    f"GPA_Delta ~ C(Primary_Use_Case) + {factorial_formula}",
    data=df,
).fit()

df["Valor_Ajustado"] = blocked.fittedvalues
df["Residuo"] = blocked.resid
df["Residuo_Padronizado"] = df["Residuo"] / np.sqrt(blocked.mse_resid)
df["Ordem_Processamento"] = np.arange(1, len(df) + 1)

yates_labels = {
    (-1, -1, -1): "(1)",
    (1, -1, -1): "a",
    (-1, 1, -1): "b",
    (1, 1, -1): "ab",
    (-1, -1, 1): "c",
    (1, -1, 1): "ac",
    (-1, 1, 1): "bc",
    (1, 1, 1): "abc",
}
df["Tratamento"] = [
    f"{yates_labels[(a, b, c)]}  A({'+' if a == 1 else '-'})"
    f" B({'+' if b == 1 else '-'}) C({'+' if c == 1 else '-'})"
    for a, b, c in df[factor_columns].itertuples(index=False, name=None)
]
yates_order = ["(1)", "a", "b", "ab", "c", "ac", "bc", "abc"]
df["Tratamento_Yates"] = [
    yates_labels[(a, b, c)]
    for a, b, c in df[factor_columns].itertuples(index=False, name=None)
]
treatment_order = [
    f"{yates_labels[key]}  A({'+' if key[0] == 1 else '-'})"
    f" B({'+' if key[1] == 1 else '-'}) C({'+' if key[2] == 1 else '-'})"
    for key in [
        (-1, -1, -1),
        (1, -1, -1),
        (-1, 1, -1),
        (1, 1, -1),
        (-1, -1, 1),
        (1, -1, 1),
        (-1, 1, 1),
        (1, 1, 1),
    ]
]

# Residuo versus resposta ajustada.
fig, ax = plt.subplots(figsize=(8.5, 5.2))
ax.scatter(
    df["Valor_Ajustado"],
    df["Residuo"],
    color="#2F6690",
    alpha=0.68,
    edgecolors="white",
    linewidths=0.25,
    s=30,
)
smooth = lowess(df["Residuo"], df["Valor_Ajustado"], frac=0.35, return_sorted=True)
ax.plot(smooth[:, 0], smooth[:, 1], color="#C44E52", linewidth=1.8, label="Tendência LOWESS")
ax.axhline(0, color="#333333", linewidth=1)
ax.set_title("94. Resíduos versus resposta ajustada — modelo com blocos", weight="bold")
ax.set_xlabel("GPA_Delta ajustado")
ax.set_ylabel("Resíduo")
ax.legend(
    loc="upper left",
    bbox_to_anchor=(1.02, 1),
    borderaxespad=0,
)
fig.tight_layout(rect=(0, 0, 0.78, 1))
fig.savefig(FIGURES / "94_residuos_vs_ajustados_blocagem_r70.png", dpi=300, bbox_inches="tight")
plt.close(fig)

# Distribuicao dos residuos nos oito tratamentos fatoriais.
fig, ax = plt.subplots(figsize=(11, 5.8))
sns.boxplot(
    data=df,
    x="Tratamento_Yates",
    y="Residuo",
    order=yates_order,
    color="#A9C7DF",
    showfliers=False,
    width=0.62,
    ax=ax,
)
sns.stripplot(
    data=df,
    x="Tratamento_Yates",
    y="Residuo",
    order=yates_order,
    color="#2F6690",
    alpha=0.48,
    jitter=0.22,
    size=3.2,
    ax=ax,
)
ax.axhline(0, color="#333333", linewidth=1)
ax.set_title("95. Resíduos por combinação fatorial (arranjo 2^3)", weight="bold")
ax.set_xlabel("Tratamento (ordem de Yates; níveis codificados)")
ax.set_ylabel("Resíduo")
ax.tick_params(axis="x", rotation=28)
fig.tight_layout()
fig.savefig(
    FIGURES / "95_residuos_por_combinacao_fatorial_blocagem_r70.png",
    dpi=300,
    bbox_inches="tight",
)
plt.close(fig)

# Grafico quantil-quantil dos residuos padronizados.
fig, ax = plt.subplots(figsize=(7.8, 5.5))
stats.probplot(df["Residuo_Padronizado"], dist="norm", plot=ax)
ax.set_title("96. Normalidade dos resíduos — gráfico Q-Q", weight="bold")
ax.set_xlabel("Quantil normal teórico")
ax.set_ylabel("Resíduo padronizado")
fig.tight_layout()
fig.savefig(FIGURES / "96_qq_residuos_blocagem_r70.png", dpi=300, bbox_inches="tight")
plt.close(fig)

# A ordem observada aqui e a de processamento do CSV, nao a de execucao experimental.
fig, ax = plt.subplots(figsize=(10.5, 4.8))
ax.scatter(
    df["Ordem_Processamento"],
    df["Residuo"],
    color="#2F6690",
    alpha=0.62,
    s=22,
    linewidths=0,
)
changes = np.flatnonzero(
    df[factor_columns].ne(df[factor_columns].shift()).any(axis=1).to_numpy()
)
for boundary in changes[1:]:
    ax.axvline(boundary + 0.5, color="#888888", linestyle=":", linewidth=0.8, alpha=0.8)
ax.axhline(0, color="#333333", linewidth=1)
ax.set_title("97. Resíduos pela ordem de processamento", weight="bold")
ax.set_xlabel("Ordem das linhas no CSV (agrupadas por combinação; não é execução experimental)")
ax.set_ylabel("Resíduo")
fig.tight_layout()
fig.savefig(
    FIGURES / "97_residuos_ordem_registros_blocagem_r70.png",
    dpi=300,
    bbox_inches="tight",
)
plt.close(fig)

# Painel de diagnóstico no formato do material de referência. O painel (d) explicita
# que não há observação de ordem experimental em vez de desenhar uma sequência artificial.
fig, axes = plt.subplots(2, 2, figsize=(12, 8), constrained_layout=True)
axes[0, 0].scatter(
    df["Valor_Ajustado"], df["Residuo"], color="#2F6690", alpha=0.62, s=22
)
axes[0, 0].plot(
    smooth[:, 0], smooth[:, 1], color="#C44E52", linewidth=1.6
)
axes[0, 0].axhline(0, color="#333333", linewidth=0.9)
axes[0, 0].set_title("(a) Resíduo vs. resposta ajustada")
axes[0, 0].set_xlabel("GPA_Delta ajustado")
axes[0, 0].set_ylabel("Resíduo")

sns.stripplot(
    data=df,
    x="Tratamento_Yates",
    y="Residuo",
    order=yates_order,
    color="#2F6690",
    alpha=0.52,
    jitter=0.2,
    size=2.8,
    ax=axes[0, 1],
)
axes[0, 1].axhline(0, color="#333333", linewidth=0.9)
axes[0, 1].set_title("(b) Resíduo por combinação")
axes[0, 1].set_xlabel("Combinação (ordem de Yates)")
axes[0, 1].set_ylabel("Resíduo")

stats.probplot(df["Residuo_Padronizado"], dist="norm", plot=axes[1, 0])
axes[1, 0].set_title("(c) Gráfico Q-Q")
axes[1, 0].set_xlabel("Quantil normal teórico")
axes[1, 0].set_ylabel("Resíduo padronizado")

axes[1, 1].axis("off")
axes[1, 1].text(
    0.5,
    0.62,
    "ORDEM EXPERIMENTAL\nNÃO REGISTRADA",
    ha="center",
    va="center",
    fontsize=13,
    weight="bold",
    color="#9B2226",
    transform=axes[1, 1].transAxes,
)
axes[1, 1].text(
    0.5,
    0.36,
    "A ordem do CSV é apenas de processamento.\n"
    "Não inferir tendência temporal ou autocorrelação.",
    ha="center",
    va="center",
    fontsize=10,
    transform=axes[1, 1].transAxes,
)
fig.suptitle("99. Diagnósticos de resíduos — análise observacional", weight="bold")
fig.savefig(
    FIGURES / "99_painel_diagnosticos_residuos_r70.png",
    dpi=300,
    bbox_inches="tight",
)
plt.close(fig)

# Comparação compacta da dispersão dos resíduos por ajuste e por combinação.
fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), constrained_layout=True)
axes[0].scatter(
    df["Valor_Ajustado"], df["Residuo"], color="#2F6690", alpha=0.62, s=22
)
axes[0].plot(smooth[:, 0], smooth[:, 1], color="#C44E52", linewidth=1.6)
axes[0].axhline(0, color="#333333", linewidth=0.9)
axes[0].set_title("(a) Resíduo vs. resposta ajustada")
axes[0].set_xlabel("GPA_Delta ajustado")
axes[0].set_ylabel("Resíduo")

sns.boxplot(
    data=df,
    x="Tratamento_Yates",
    y="Residuo",
    order=yates_order,
    color="#A9C7DF",
    showfliers=False,
    ax=axes[1],
)
sns.stripplot(
    data=df,
    x="Tratamento_Yates",
    y="Residuo",
    order=yates_order,
    color="#2F6690",
    alpha=0.42,
    jitter=0.2,
    size=2.5,
    ax=axes[1],
)
axes[1].axhline(0, color="#333333", linewidth=0.9)
axes[1].set_title("(b) Resíduo por combinação")
axes[1].set_xlabel("Combinação (ordem de Yates)")
axes[1].set_ylabel("Resíduo")
fig.suptitle(
    "100. Inspeção visual da variabilidade dos resíduos",
    weight="bold",
)
fig.savefig(
    FIGURES / "100_painel_homoscedasticidade_residuos_r70.png",
    dpi=300,
    bbox_inches="tight",
)
plt.close(fig)

# Medias das combinacoes fatoriais dentro de cada bloco natural.
block_cells = (
    df.groupby(["Primary_Use_Case", "Tratamento"], observed=True)["GPA_Delta"]
    .mean()
    .rename("Media_GPA_Delta")
    .reset_index()
)
block_order = sorted(df["Primary_Use_Case"].unique())
block_means = df.groupby("Primary_Use_Case", observed=True)["GPA_Delta"].mean()
offsets = np.linspace(-0.2, 0.2, len(treatment_order))
fig, ax = plt.subplots(figsize=(10, 5.8))
for x_position, block_name in enumerate(block_order):
    means = (
        block_cells[block_cells["Primary_Use_Case"] == block_name]
        .set_index("Tratamento")
        .reindex(treatment_order)["Media_GPA_Delta"]
    )
    ax.scatter(
        x_position + offsets,
        means,
        color="#2F6690",
        alpha=0.75,
        s=38,
        label="Média da combinação" if x_position == 0 else None,
    )
    ax.scatter(
        x_position,
        block_means.loc[block_name],
        color="black",
        marker="D",
        s=55,
        zorder=3,
        label="Média do bloco" if x_position == 0 else None,
    )
ax.set_xticks(
    np.arange(len(block_order)),
    block_order,
    rotation=35,
    ha="right",
)
ax.set_title("98. Variação entre blocos e combinações fatoriais", weight="bold")
ax.set_xlabel("Bloco natural: caso de uso principal da IA")
ax.set_ylabel("Média de GPA_Delta")
ax.legend(
    title="Médias",
    loc="upper left",
    bbox_to_anchor=(1.02, 1),
    borderaxespad=0,
)
fig.tight_layout(rect=(0, 0, 0.76, 1))
fig.savefig(
    FIGURES / "98_variacao_entre_blocos_tratamentos_r70.png",
    dpi=300,
    bbox_inches="tight",
)
plt.close(fig)

shapiro = stats.shapiro(df["Residuo_Padronizado"])
residual_groups = [
    group["Residuo"].to_numpy()
    for _, group in df.groupby("Tratamento", observed=True)
]
levene = stats.levene(*residual_groups)
breusch_pagan = het_breuschpagan(
    df["Residuo"],
    sm.add_constant(df["Valor_Ajustado"]),
)
baseline_mse = float(baseline.mse_resid)
blocked_mse = float(blocked.mse_resid)
diagnostics = pd.DataFrame(
    [
        {
            "N": len(df),
            "Blocos": df["Primary_Use_Case"].nunique(),
            "Combinacoes_fatoriais": len(observed_combinations),
            "RMSE_residuos_modelo_blocado": float(np.sqrt(blocked_mse)),
            "Shapiro_W": float(shapiro.statistic),
            "Shapiro_p": float(shapiro.pvalue),
            "Levene_residuos_por_tratamento_F": float(levene.statistic),
            "Levene_residuos_por_tratamento_p": float(levene.pvalue),
            "Breusch_Pagan_vs_ajustado_LM": float(breusch_pagan[0]),
            "Breusch_Pagan_vs_ajustado_p": float(breusch_pagan[1]),
            "MSE_fatorial_sem_bloco": baseline_mse,
            "MSE_fatorial_com_bloco": blocked_mse,
            "Reducao_MSE_blocagem_pct": 100 * (1 - blocked_mse / baseline_mse),
            "Ordem_execucao_disponivel": False,
        }
    ]
)
diagnostics.to_csv(
    ROOT / "tabela_diagnosticos_residuos_blocagem_r70.csv",
    index=False,
)

residual_records = df[
    [
        "Student_ID",
        "A",
        "B",
        "F_C",
        "Primary_Use_Case",
        "GPA_Delta",
        "Valor_Ajustado",
        "Residuo",
        "Residuo_Padronizado",
        "Ordem_Processamento",
    ]
].rename(
    columns={
        "F_C": "C",
        "Ordem_Processamento": "analysis_processing_order",
    }
)
residual_records["experiment_execution_order"] = pd.Series(
    pd.NA, index=residual_records.index, dtype="Int64"
)
residual_records.to_csv(ROOT / "registro_residuos_analise_r70.csv", index=False)

print(f"Diagnósticos gerados em {FIGURES}")
print(diagnostics.to_string(index=False))
