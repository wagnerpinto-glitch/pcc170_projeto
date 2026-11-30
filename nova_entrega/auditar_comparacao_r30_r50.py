"""Recalcula e audita as amostras existentes sem modificar os resultados originais."""

from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats


ROOT = Path(__file__).resolve().parent
DATASET = ROOT.parent / "csv" / "ai_student_impact_dataset.csv"
FACTORS = {
    "A": "Traditional_Study_Hours",
    "B": "Weekly_GenAI_Hours",
    "C": "Anxiety_Level_During_Exams",
}
TERMS = ("A", "B", "AB", "C", "AC", "BC", "ABC")
CELLS = list(product((-1, 1), repeat=3))


def effects(groups):
    means = np.array([group.mean() for group in groups])
    signs = np.array([[np.prod([cell["ABC".index(f)] for f in term])
                       for term in TERMS] for cell in CELLS])
    return signs.T @ means / 4


def analyze(groups):
    r = len(groups[0])
    if any(len(group) != r for group in groups):
        raise ValueError("A análise exige o mesmo número de alunos em cada célula.")
    df = 8 * (r - 1)
    mse = sum(((group - group.mean()) ** 2).sum() for group in groups) / df
    estimates = effects(groups)
    se = np.sqrt(mse / (2 * r))
    margin = stats.t.ppf(0.975, df) * se
    p = 2 * stats.t.sf(abs(estimates / se), df)
    order = np.argsort(p)
    adjusted = np.empty(7)
    adjusted[order] = np.minimum(1, np.maximum.accumulate(p[order] * np.arange(7, 0, -1)))
    cell_var = np.array([group.var(ddof=1) for group in groups])
    # Variância de cada contraste com variâncias distintas entre células.
    components = cell_var / (16 * r)
    robust_se = np.sqrt(components.sum())
    robust_df = components.sum() ** 2 / np.sum(components ** 2 / (r - 1))
    robust_p = 2 * stats.t.sf(abs(estimates / robust_se), robust_df)
    return estimates, se, margin, p, adjusted, robust_se, robust_p


def main():
    df = pd.read_csv(DATASET)
    required = list(FACTORS.values()) + ["Student_ID", "Major_Category", "Year_of_Study",
                                        "Pre_Semester_GPA", "Post_Semester_GPA"]
    if df[required].isna().any().any() or df["Student_ID"].duplicated().any():
        raise ValueError("Dados ausentes nas variáveis exigidas ou Student_ID duplicado.")
    sub = df.loc[(df.Major_Category == "STEM") & (df.Year_of_Study == "Junior")].copy()
    sub["GPA_Delta"] = sub.Post_Semester_GPA - sub.Pre_Semester_GPA
    for factor, column in FACTORS.items():
        sub[factor] = np.where(sub[column] >= sub[column].median(), 1, -1)
    populations = [sub.loc[(sub[["A", "B", "C"]] == list(cell)).all(axis=1)]
                   for cell in CELLS]
    if any(len(group) < 50 for group in populations):
        raise ValueError("Há célula com menos de 50 alunos.")
    print("Versões:", "numpy", np.__version__, "pandas", pd.__version__)
    print("Total:", len(df), "STEM Junior:", len(sub))
    print("Contagem área:", df.Major_Category.value_counts().sort_index().to_dict())
    print("Cortes:", {factor: sub[column].median() for factor, column in FACTORS.items()})
    print("Células (A,B,C; N; média; variância):")
    for cell, group in zip(CELLS, populations):
        print(cell, len(group), round(group.GPA_Delta.mean(), 6),
              round(group.GPA_Delta.var(), 6))
    print("Efeitos nas 8 células completas:", dict(zip(TERMS, effects(
        [group.GPA_Delta.to_numpy() for group in populations]))))
    print("Teto GPA pós (subgrupo):", int((sub.Post_Semester_GPA == 4).sum()))
    print("Correlação Spearman B,Y:", stats.spearmanr(sub.Weekly_GenAI_Hours, sub.GPA_Delta))

    samples = {}
    for r in (30, 50):
        saved = pd.read_csv(ROOT / f"amostra_experimental_{8 * r}_alunos.csv")
        drawn = pd.concat([g.sample(n=r, random_state=123) for g in populations])
        if saved.Student_ID.duplicated().any() or set(saved.Student_ID) != set(drawn.Student_ID):
            raise ValueError(f"A amostra r={r} não reproduz o sorteio documentado.")
        expected = drawn.set_index("Student_ID").sort_index()
        observed = saved.set_index("Student_ID").sort_index()
        for column in df.columns.drop("Student_ID"):
            if not observed[column].equals(expected[column]):
                raise ValueError(f"A amostra r={r} difere do CSV original: {column}.")
        if not np.allclose(observed.GPA_Delta, expected.GPA_Delta):
            raise ValueError(f"GPA_Delta inconsistente na amostra r={r}.")
        if not observed[["A", "B", "C"]].equals(expected[["A", "B", "C"]]):
            raise ValueError(f"Células inconsistentes na amostra r={r}.")
        groups = [drawn.loc[(drawn[["A", "B", "C"]] == list(cell)).all(axis=1),
                            "GPA_Delta"].to_numpy() for cell in CELLS]
        result = analyze(groups)
        published = pd.read_csv(ROOT / f"tabela_anova_projeto_fatorial_2k_r{r}.csv")
        if not np.allclose(published["Efeito Estimado"], result[0], atol=0.00005):
            raise ValueError(f"Efeitos publicados não coincidem para r={r}.")
        if not np.allclose(published["p-valor"], result[3], rtol=0.005, atol=1e-14):
            raise ValueError(f"Valores-p publicados não coincidem para r={r}.")
        samples[r] = set(drawn.Student_ID)
        print(f"\nr={r}; n={len(saved)}; média={drawn.GPA_Delta.mean():.6f}; "
              f"SE={result[1]:.6f}; margem={result[2]:.6f}; "
              f"SE heterogêneo={result[5]:.6f}")
        print("termo efeito p_nominal p_Holm p_Welch")
        for term, estimate, p, holm, robust in zip(TERMS, result[0], result[3],
                                                   result[4], result[6]):
            print(term, f"{estimate:+.6f}", f"{p:.6g}", f"{holm:.6g}", f"{robust:.6g}")
        residuals = np.concatenate([g - g.mean() for g in groups])
        print("Shapiro", stats.shapiro(residuals), "Levene", stats.levene(*groups))

    print("\nSobreposição r30/r50:", len(samples[30] & samples[50]),
          "r30 contido em r50:", samples[30] <= samples[50])
    print("Correlação B/Y Pearson, Spearman:",
          stats.pearsonr(sub.Weekly_GenAI_Hours, sub.GPA_Delta).statistic,
          stats.spearmanr(sub.Weekly_GenAI_Hours, sub.GPA_Delta).statistic)

    # Reamostragens independentes, sem reposição, das células do arquivo disponível.
    rng = np.random.default_rng(20261129)
    repetitions = 2000
    counts = np.zeros((2, 3), dtype=int)
    b_estimates = np.empty((2, repetitions))
    for i in range(repetitions):
        draws = [rng.choice(g.GPA_Delta.to_numpy(), size=50, replace=False)
                 for g in populations]
        for j, r in enumerate((30, 50)):
            result = analyze([draw[:r] for draw in draws])
            b_estimates[j, i] = result[0][1]
            counts[j] += (result[3][1] < .05, result[4][1] < .05, result[0][1] > 0)
    for j, r in enumerate((30, 50)):
        print(f"Simulação r={r}, {repetitions} sorteios aninhados: "
              f"B p<0,05={counts[j, 0] / repetitions:.4f}; "
              f"Holm<0,05={counts[j, 1] / repetitions:.4f}; "
              f"B positivo={counts[j, 2] / repetitions:.4f}; "
              f"quantis B={np.quantile(b_estimates[j], [.025, .5, .975])}")


if __name__ == "__main__":
    main()
