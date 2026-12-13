"""
Blocagem, estabilidade e decisao para o arranjo fatorial 2^3 da nova entrega.

Usa a amostra r=70 (N=560) e trata Caso_de_Uso como bloco natural:
cada bloco contem os oito tratamentos A x B x C.
"""

import os
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import statsmodels.formula.api as smf


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "amostra_experimental_560_alunos.csv"
OUT_TABLE = ROOT
OUT_FIG = ROOT / "figures"
OUT_FIG.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid", font_scale=1.05)
os.environ.setdefault("MPLCONFIGDIR", "/tmp/mplconfig")


def fatorial_effect(model, term):
    """Em codificacao -1/+1, o efeito fatorial e 2 vezes o coeficiente."""
    return 2 * model.params[term]


def fatorial_effect_ci(model, term, alpha=0.10):
    ci = model.conf_int(alpha=alpha).loc[term]
    beta = model.params[term]
    se = model.bse[term]
    return 2 * beta, 2 * (beta - se * (model.tvalues[term] - ci[1])) if False else None


def model_rows(name, model):
    sst = float(model.centered_tss)
    sse = float(model.ssr)
    return {
        "Modelo": name,
        "GL_modelo": int(model.df_model),
        "GL_erro": int(model.df_resid),
        "R2_pct": round(model.rsquared * 100, 2),
        "R2_aj_pct": round(model.rsquared_adj * 100, 2),
        "SSE_pct": round(sse / sst * 100, 2),
        "MS_erro": round(model.mse_resid, 6),
        "AIC": round(model.aic, 2),
    }


def effect_row(model, term, label):
    ci = model.conf_int(alpha=0.10).loc[term]
    return {
        "Fonte": label,
        "Efeito": round(fatorial_effect(model, term), 6),
        "EP": round(2 * model.bse[term], 6),
        "IC90_inferior": round(2 * ci[0], 6),
        "IC90_superior": round(2 * ci[1], 6),
        "p_valor": float(model.pvalues[term]),
    }


df = pd.read_csv(DATA).copy()
df = df.rename(columns={"C": "F_C"})

covariates = [
    "Pre_Semester_GPA",
    "Skill_Retention_Score",
    "Tool_Diversity",
    "Perceived_AI_Dependency",
]
for col in covariates:
    df[f"{col}_c"] = df[col] - df[col].mean()

# Validacao: cada bloco deve conter os oito tratamentos planejados.
cell_counts = df.groupby(["Primary_Use_Case", "A", "B", "F_C"]).size()
blocks = sorted(df["Primary_Use_Case"].unique())
coverage = df.groupby("Primary_Use_Case").apply(
    lambda g: g[["A", "B", "F_C"]].drop_duplicates().shape[0],
    include_groups=False,
)
if not coverage.eq(8).all():
    raise ValueError("Caso de uso nao forma blocos completos: cada bloco deve conter 2^3 celulas.")

factor_formula = "A * B * F_C"
baseline = smf.ols(f"GPA_Delta ~ {factor_formula}", data=df).fit()
blocked = smf.ols(
    f"GPA_Delta ~ C(Primary_Use_Case) + {factor_formula}",
    data=df,
).fit()
blocked_ancova = smf.ols(
    "GPA_Delta ~ C(Primary_Use_Case) + A * B * F_C"
    " + Pre_Semester_GPA_c + Skill_Retention_Score_c"
    " + Tool_Diversity_c + Perceived_AI_Dependency_c",
    data=df,
).fit()

model_comparison = pd.DataFrame([
    model_rows("1. Fatorial sem bloco", baseline),
    model_rows("2. Fatorial com 5 blocos por caso de uso", blocked),
    model_rows("3. Blocos + 4 covariaveis", blocked_ancova),
])
model_comparison.to_csv(OUT_TABLE / "tabela_blocagem_modelos_r70.csv", index=False)

terms = [
    ("A", "A (Estudo tradicional)"),
    ("B", "B (Uso de GenAI)"),
    ("A:B", "AB (Estudo x GenAI)"),
    ("F_C", "C (Ansiedade)"),
    ("A:F_C", "AC (Estudo x Ansiedade)"),
    ("B:F_C", "BC (GenAI x Ansiedade)"),
    ("A:B:F_C", "ABC (Interacao triplice)"),
]
effects = []
for label, model_name in [
    ("Sem bloco", baseline),
    ("Com blocos", blocked),
    ("Blocos + 4 covariaveis", blocked_ancova),
]:
    for term, source in terms:
        row = effect_row(model_name, term, source)
        row["Modelo"] = label
        effects.append(row)
effect_table = pd.DataFrame(effects)
effect_table.to_csv(OUT_TABLE / "tabela_blocagem_efeitos_r70.csv", index=False)

# Estabilidade entre blocos: retirar um caso de uso por vez.
loo_rows = []
for held_out in blocks:
    training = df[df["Primary_Use_Case"] != held_out].copy()
    model = smf.ols(
        "GPA_Delta ~ C(Primary_Use_Case) + A * B * F_C"
        " + Pre_Semester_GPA_c + Skill_Retention_Score_c"
        " + Tool_Diversity_c + Perceived_AI_Dependency_c",
        data=training,
    ).fit()
    for term, label in terms:
        row = effect_row(model, term, label)
        row["Bloco_retirado"] = held_out
        loo_rows.append(row)
loo = pd.DataFrame(loo_rows)
loo.to_csv(OUT_TABLE / "tabela_blocagem_leave_one_block_out_r70.csv", index=False)

# Metricas por bloco e por celula do arranjo.
block_cell = (
    df.groupby(["Primary_Use_Case", "A", "B", "F_C"], observed=True)["GPA_Delta"]
      .agg(["mean", "std", "count"])
      .reset_index()
)
block_cell.to_csv(OUT_TABLE / "tabela_blocagem_medias_celulas_r70.csv", index=False)

block_means = (
    df.groupby(["Primary_Use_Case", "A", "B", "F_C"], observed=True)["GPA_Delta"]
      .mean()
      .reset_index()
)
block_means["Tratamento"] = (
    "A" + block_means["A"].map({-1: "(-)", 1: "(+)"})
    + " B" + block_means["B"].map({-1: "(-)", 1: "(+)"})
    + " C" + block_means["F_C"].map({-1: "(-)", 1: "(+)"})
)

# Figura 1: reducao do erro pelos blocos.
plot_df = model_comparison.copy()
fig, ax = plt.subplots(figsize=(8, 4.8))
colors = ["#9E9E9E", "#4C78A8", "#1B7F5A"]
ax.bar(plot_df["Modelo"], plot_df["SSE_pct"], color=colors, edgecolor="black")
ax.invert_yaxis()
ax.set_ylabel("SSE relativo ao SST (%)")
ax.set_title("81B. Bloco + covariaveis: reducao do erro experimental")
for i, value in enumerate(plot_df["SSE_pct"]):
    ax.text(i, value - 1.2, f"{value:.2f}%", ha="center", va="top", color="white", weight="bold")
plt.xticks(rotation=12, ha="right")
plt.tight_layout()
fig.savefig(OUT_FIG / "86_blocagem_sse_modelos_r70.png", dpi=300, bbox_inches="tight")
plt.close(fig)

# Figura 2: efeito A com IC 90% nos modelos.
primary = pd.DataFrame([
    {
        "Modelo": label,
        "Efeito": effect_row(model, "A", "A")[ "Efeito"],
        "Inferior": effect_row(model, "A", "A")[ "IC90_inferior"],
        "Superior": effect_row(model, "A", "A")[ "IC90_superior"],
    }
    for label, model in [
        ("Sem bloco", baseline),
        ("Com blocos", blocked),
        ("Blocos + cov.", blocked_ancova),
    ]
])
fig, ax = plt.subplots(figsize=(8, 4.8))
x = np.arange(len(primary))
yerr = np.vstack([primary["Efeito"] - primary["Inferior"], primary["Superior"] - primary["Efeito"]])
ax.errorbar(x, primary["Efeito"], yerr=yerr, fmt="o", capsize=5, color="#1B7F5A", lw=2)
ax.axhline(0, color="#333333", ls="--", lw=1)
ax.axhspan(-0.05, 0.05, color="#F0F0F0", alpha=0.8)
ax.set_xticks(x, primary["Modelo"])
ax.set_ylabel("Efeito fatorial ajustado de A")
ax.set_title("87B. Estimativa principal de A por modelo")
plt.tight_layout()
fig.savefig(OUT_FIG / "87_blocagem_efeito_A_ic90_r70.png", dpi=300, bbox_inches="tight")
plt.close(fig)

# Figura 3: leave-one-block-out para efeito A.
loo_a = loo[loo["Fonte"] == "A (Estudo tradicional)"].copy()
fig, ax = plt.subplots(figsize=(8, 4.8))
ax.errorbar(
    np.arange(len(loo_a)),
    loo_a["Efeito"],
    yerr=np.vstack([loo_a["Efeito"] - loo_a["IC90_inferior"], loo_a["IC90_superior"] - loo_a["Efeito"]],
                   ),
    fmt="o",
    capsize=5,
    color="#4C78A8",
)
full_effect = effect_row(blocked_ancova, "A", "A")
ax.axhline(full_effect["Efeito"], color="#1B7F5A", ls="-", lw=2,
           label=f"Modelo completo: {full_effect['Efeito']:.4f}")
ax.axhline(0, color="#333333", ls="--", lw=1)
ax.set_xticks(np.arange(len(loo_a)), loo_a["Bloco_retirado"], rotation=20, ha="right")
ax.set_ylabel("Efeito fatorial ajustado de A")
ax.set_title("88B. Estabilidade de A ao retirar cada bloco")
ax.legend()
plt.tight_layout()
fig.savefig(OUT_FIG / "88_blocagem_leave_one_block_out_A_r70.png", dpi=300, bbox_inches="tight")
plt.close(fig)

# Figura 4: floresta dos efeitos ajustados no modelo completo.
adjusted = effect_table[effect_table["Modelo"] == "Blocos + 4 covariaveis"].copy()
adjusted = adjusted.iloc[::-1]
fig, ax = plt.subplots(figsize=(9, 5.8))
y = np.arange(len(adjusted))
ax.errorbar(
    adjusted["Efeito"], y,
    xerr=np.vstack([
        adjusted["Efeito"] - adjusted["IC90_inferior"],
        adjusted["IC90_superior"] - adjusted["Efeito"],
    ]),
    fmt="o", capsize=4, lw=2, color="#4C78A8",
)
colors = ["#1B7F5A" if p < 0.05 else "#9E9E9E" for p in adjusted["p_valor"]]
ax.scatter(adjusted["Efeito"], y, c=colors, s=48, zorder=3)
ax.axvline(0, color="#333333", ls="--", lw=1.2)
ax.set_yticks(y, adjusted["Fonte"])
ax.set_xlabel("Efeito fatorial ajustado (IC 90%)")
ax.set_title("89B. Efeitos fatoriais ajustados por blocos e covariaveis")
for yi, (_, row) in enumerate(adjusted.iterrows()):
    ax.text(row["IC90_superior"] + 0.004, yi, f"p={row['p_valor']:.4f}",
            va="center", fontsize=8)
ax.set_xlim(min(adjusted["IC90_inferior"].min() - 0.02, -0.08),
            max(adjusted["IC90_superior"].max() + 0.035, 0.12))
plt.tight_layout()
fig.savefig(OUT_FIG / "89_blocagem_floresta_efeitos_ajustados_r70.png",
            dpi=300, bbox_inches="tight")
plt.close(fig)

# Figura 5: medias por bloco e tratamento.
heatmap = block_means.pivot_table(
    index="Tratamento", columns="Primary_Use_Case",
    values="GPA_Delta", aggfunc="mean",
).reindex(sorted(block_means["Tratamento"].unique()))
fig, ax = plt.subplots(figsize=(10, 7))
sns.heatmap(heatmap, annot=True, fmt=".3f", cmap="RdYlGn",
            center=df["GPA_Delta"].mean(), linewidths=.5, ax=ax,
            cbar_kws={"label": "Media de GPA_Delta"})
ax.set_xlabel("Bloco: Caso de uso principal")
ax.set_ylabel("Tratamento fatorial")
ax.set_title("90B. Desempenho medio em cada bloco e tratamento")
plt.tight_layout()
fig.savefig(OUT_FIG / "90_blocagem_heatmap_bloco_tratamento_r70.png",
            dpi=300, bbox_inches="tight")
plt.close(fig)

# Figura 6: efeito das covariaveis no modelo com blocos.
cov_rows = []
for col in covariates:
    term = f"{col}_c"
    ci = blocked_ancova.conf_int(alpha=0.10).loc[term]
    cov_rows.append({
        "Covariavel": col,
        "Beta": blocked_ancova.params[term],
        "IC90_inferior": ci[0],
        "IC90_superior": ci[1],
        "p_valor": blocked_ancova.pvalues[term],
    })
cov_effects = pd.DataFrame(cov_rows)
cov_effects.to_csv(OUT_TABLE / "tabela_blocagem_covariaveis_r70.csv", index=False)
cov_effects = cov_effects.iloc[::-1]
fig, ax = plt.subplots(figsize=(8.5, 4.8))
y = np.arange(len(cov_effects))
ax.errorbar(
    cov_effects["Beta"], y,
    xerr=np.vstack([
        cov_effects["Beta"] - cov_effects["IC90_inferior"],
        cov_effects["IC90_superior"] - cov_effects["Beta"],
    ]),
    fmt="o", capsize=5, lw=2, color="#B76532",
)
ax.axvline(0, color="#333333", ls="--", lw=1)
ax.set_yticks(y, cov_effects["Covariavel"])
ax.set_xlabel("Coeficiente ajustado (IC 90%)")
ax.set_title("91B. Covariaveis no modelo com blocos")
for yi, (_, row) in enumerate(cov_effects.iterrows()):
    ax.text(row["IC90_superior"] + 0.002, yi, f"p={row['p_valor']:.4g}",
            va="center", fontsize=9)
plt.tight_layout()
fig.savefig(OUT_FIG / "91_blocagem_covariaveis_ic90_r70.png",
            dpi=300, bbox_inches="tight")
plt.close(fig)

# Figura 7: estabilidade dos efeitos principais nos cinco bloqueios.
loo_selected = loo[loo["Fonte"].isin([
    "A (Estudo tradicional)",
    "B (Uso de GenAI)",
    "AC (Estudo x Ansiedade)",
])].copy()
loo_pivot = loo_selected.pivot(index="Fonte", columns="Bloco_retirado", values="Efeito")
loo_lower = loo_selected.pivot(index="Fonte", columns="Bloco_retirado", values="IC90_inferior")
loo_upper = loo_selected.pivot(index="Fonte", columns="Bloco_retirado", values="IC90_superior")
loo_pivot.to_csv(OUT_TABLE / "tabela_blocagem_loo_efeitos_selecionados_r70.csv")

fig, axes = plt.subplots(1, 3, figsize=(12, 4.5), sharey=False)
for ax, source in zip(axes, ["A (Estudo tradicional)",
                             "B (Uso de GenAI)",
                             "AC (Estudo x Ansiedade)"]):
    sub = loo_selected[loo_selected["Fonte"] == source].copy()
    x = np.arange(len(sub))
    ax.errorbar(
        x, sub["Efeito"],
        yerr=np.vstack([sub["Efeito"] - sub["IC90_inferior"],
                        sub["IC90_superior"] - sub["Efeito"]]),
        fmt="o", capsize=4, lw=1.8, color="#4C78A8",
    )
    ax.axhline(0, color="#333333", ls="--", lw=1)
    ax.axhline(sub["Efeito"].mean(), color="#B76532", ls=":", lw=1.5,
               label="Media dos cenarios")
    ax.set_xticks(x, sub["Bloco_retirado"], rotation=35, ha="right", fontsize=8)
    ax.set_title(source)
    ax.set_ylabel("Efeito ajustado")
    ax.legend(fontsize=8)
plt.suptitle("92B. Sensibilidade dos achados ao retirar um bloco",
             fontsize=13, weight="bold")
plt.tight_layout()
fig.savefig(OUT_FIG / "92_blocagem_sensibilidade_achados_r70.png",
            dpi=300, bbox_inches="tight")
plt.close(fig)

# Figura 8: media marginal ajustada da interacao A x C.
pred_rows = []
for a_value in [-1, 1]:
    for c_value in [-1, 1]:
        pred = df.copy()
        pred["A"] = a_value
        pred["B"] = 0
        pred["F_C"] = c_value
        predicted = float(blocked_ancova.predict(pred).mean())
        pred_rows.append({
            "A": a_value,
            "C": c_value,
            "GPA_Delta_medio_ajustado": predicted,
        })
pred_ac = pd.DataFrame(pred_rows)
pred_ac.to_csv(OUT_TABLE / "tabela_blocagem_marginal_A_C_r70.csv", index=False)
pred_table = pred_ac.pivot(index="C", columns="A",
                           values="GPA_Delta_medio_ajustado")
fig, ax = plt.subplots(figsize=(7, 5))
marks = ["A(-)", "A(+)"]
lines = []
for c_value, color in [(-1, "#4472C4"), (1, "#C00000")]:
    sub = pred_ac[pred_ac["C"] == c_value].sort_values("A")
    line, = ax.plot(sub["A"], sub["GPA_Delta_medio_ajustado"],
                    marker="o", lw=2.5, color=color,
                    label=f"C({'+' if c_value == 1 else '-'})")
    lines.append(line)
    for x, y in zip(sub["A"], sub["GPA_Delta_medio_ajustado"]):
        ax.text(x, y + 0.003, f"{y:.4f}", ha="center", fontsize=9)
ax.axhline(0, color="#333333", ls="--", lw=1)
ax.set_xticks([-1, 1], ["A(-)", "A(+)"])
ax.set_ylabel("GPA_Delta marginal ajustado")
ax.set_title("93B. Interacao ajustada A x C")
ax.legend(title="Ansiedade")
plt.tight_layout()
fig.savefig(OUT_FIG / "93_blocagem_interacao_A_C_marginal_r70.png",
            dpi=300, bbox_inches="tight")
plt.close(fig)

# Regra de decisao: o efeito principal de A permanece positivo, significativo e positivo
# em todos os cenarios leave-one-block-out.
decision = {
    "Criterio": "A positivo e estatisticamente sustentado",
    "Efeito_A_completo": full_effect["Efeito"],
    "IC90_A_inferior": full_effect["IC90_inferior"],
    "IC90_A_superior": full_effect["IC90_superior"],
    "p_valor_A": full_effect["p_valor"],
    "Efeito_A_min_loo": float(loo_a["Efeito"].min()),
    "Efeito_A_max_loo": float(loo_a["Efeito"].max()),
    "Estavel_em_todos_os_blocos": bool((loo_a["IC90_inferior"] > 0).all()),
}
pd.DataFrame([decision]).to_csv(OUT_TABLE / "tabela_blocagem_decisao_r70.csv", index=False)

print("Arquivos gerados em", ROOT)
print(model_comparison.to_string(index=False))
print("\nDecisao:", decision)
