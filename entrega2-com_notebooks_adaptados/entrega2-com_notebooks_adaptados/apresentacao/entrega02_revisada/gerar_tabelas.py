from pathlib import Path
from shutil import copyfile

import matplotlib.pyplot as plt
import pandas as pd


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / "dados"


def numero(value, decimals=3):
    return f"{value:.{decimals}f}".replace(".", ",")


def pvalor(value):
    return "$<0{,}001$" if value < 0.001 else numero(value, 4)


cells = pd.read_csv(DATA / "diagnostico_celulas.csv").set_index("celula")
effects = pd.read_csv(DATA / "efeitos_ic.csv", index_col=0)
model = pd.read_csv(DATA / "decomposicao_global.csv").iloc[0]
diagnostic = pd.read_csv(DATA / "diagnostico_individual.csv").iloc[0]
factorial = pd.read_csv(DATA / "df_factorial.csv")
means = factorial.groupby(["A", "B", "C"]).Delta_GPA.mean()

for source, target in [
    ("03_boxplot_bruto_por_celula.png", "boxplot.png"),
    ("04_diagnostico_residuos.png", "residuos.png"),
    ("04c_residuos_por_celula.png", "residuos_celula.png"),
]:
    copyfile(ROOT / "figuras" / source, HERE / target)

for start in (1, 5):
    fig, axes = plt.subplots(2, 2, figsize=(9, 5.5), sharex=True, sharey=True)
    for cell, ax in zip(range(start, start + 4), axes.flat):
        data = factorial.loc[factorial.celula == cell, "Delta_GPA"]
        ax.hist(data, bins=25, color="#4477aa", edgecolor="white", linewidth=.3)
        ax.set(title=f"Célula {cell} (n={len(data)})", xlabel="ΔGPA", ylabel="Alunos")
        ax.grid(axis="y", alpha=.2)
    fig.tight_layout()
    fig.savefig(HERE / f"distribuicoes_{start}_{start + 3}.png", dpi=180)
    plt.close(fig)

names = ["(1)", "a", "b", "ab", "c", "ac", "bc", "abc"]
rows = []
for i, name in enumerate(names, 1):
    row = cells.loc[i]
    signs = factorial.loc[factorial.celula == i, ["A", "B", "C"]].drop_duplicates()
    if len(signs) != 1:
        raise ValueError(f"Codificação inconsistente na célula {i}")
    a, b, c = signs.iloc[0]
    rows.append(
        f"{name} & {int(a):+d} & {int(b):+d} & {int(c):+d} & "
        f"{int(row['n'])} & {numero(row['media'])} & {numero(row['dp'])} \\\\"
    )
(HERE / "tabela_celulas.tex").write_text(
    "\\begin{tabular}{lrrrrrr}\n\\toprule\n"
    "Yates & A & B & C & Alunos & Média $\\Delta$GPA & DP \\\\\n\\midrule\n"
    + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n", encoding="utf-8"
)

rows = []
for name in ["A", "B", "C", "AB", "AC", "BC", "ABC"]:
    row = effects.loc[name]
    rows.append(
        f"{name} & {numero(row.efeito, 4)} & "
        f"[{numero(row.ic95_inf, 4)}; {numero(row.ic95_sup, 4)}] & "
        f"{pvalor(row.p_hc3)} & {pvalor(row.p_hc3_holm)} \\\\"
    )
(HERE / "tabela_efeitos.tex").write_text(
    "\\begin{tabular}{lrcrr}\n\\toprule\n"
    "Termo & Efeito & IC95\\% bootstrap & $p$ HC3 & $p$ Holm \\\\\n\\midrule\n"
    + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n", encoding="utf-8"
)

simple = {
    b: sum(means.loc[1, b, c] - means.loc[-1, b, c] for c in (-1, 1)) / 2
    for b in (-1, 1)
}
macros = {
    "SST": numero(model.sst),
    "SSE": numero(model.sse),
    "SSR": numero(model.ssr),
    "Rdois": numero(model.r2, 4),
    "ResPercent": numero(100 * model.fracao_residual, 1),
    "TetoPercent": numero(100 * diagnostic.proporcao_teto_post_gpa, 1),
    "CelQuatroNeg": numero(100 * cells.loc[4, "proporcao_negativa"], 1),
    "CelQuatroSSE": numero(100 * cells.loc[4, "fracao_sse"], 1),
    "ABBaixo": numero(simple[-1], 4),
    "ABAlto": numero(simple[1], 4),
}
(HERE / "numeros.tex").write_text(
    "\n".join(f"\\newcommand{{\\{name}}}{{{value}}}" for name, value in macros.items()) + "\n",
    encoding="utf-8",
)

fig, ax = plt.subplots(figsize=(7, 4))
for b, label in [(-1, "Ansiedade baixa"), (1, "Ansiedade alta")]:
    values = [sum(means.loc[a, b, c] for c in (-1, 1)) / 2 for a in (-1, 1)]
    ax.plot([-1, 1], values, marker="o", linewidth=2, label=label)
ax.set_xticks([-1, 1], ["Ativo", "Passivo"])
ax.set(xlabel="Modo de uso de IA", ylabel="Média de ΔGPA",
       title="Médias fatoriais: pesos iguais sobre estudo")
ax.legend()
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(HERE / "interacao_ab.png", dpi=180)
plt.close(fig)
