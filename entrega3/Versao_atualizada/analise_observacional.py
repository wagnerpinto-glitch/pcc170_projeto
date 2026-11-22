#!/usr/bin/env python3
"""Reproduce the observational factorial analysis for PCC170 Entrega 3."""

from __future__ import annotations

import hashlib
import platform
from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

from matplotlib.figure import Figure
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy
import seaborn as sns
import statsmodels
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
from statsmodels.stats.multitest import multipletests


ROOT = Path(__file__).resolve().parents[2]
VERSION_ROOT = Path(__file__).resolve().parent
VERSION_NAME = VERSION_ROOT.name
CSV_PATH = ROOT / "csv" / "ai_student_impact_dataset.csv"
OUTPUT = VERSION_ROOT / "analise_observacional"
DATA_DIR = OUTPUT / "dados"
FIG_DIR = OUTPUT / "figuras"
REPORT_FIG_DIR = VERSION_ROOT / "Relatorio_Latex" / "figuras"
SEED = 42
N_BOOT = 5_000
PASSIVE_USE_CASES = {"Copywriting/Drafting", "Direct_Answer_Generation"}
EFFECTS = ("A", "B", "C", "AB", "AC", "BC", "ABC")
CELLS = [(a, b, c) for c in (-1, 1) for b in (-1, 1) for a in (-1, 1)]
YATES = ("(1)", "a", "b", "ab", "c", "ac", "bc", "abc")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def save_figure(fig: Figure, filename: str) -> None:
    fig.savefig(FIG_DIR / filename, dpi=180)
    fig.savefig(REPORT_FIG_DIR / f"obs_{filename}", dpi=180)


def effect_signs() -> np.ndarray:
    signs = []
    for a, b, c in CELLS:
        signs.append((a, b, c, a * b, a * c, b * c, a * b * c))
    return np.asarray(signs, dtype=float)


def bootstrap_cell_means(
    groups: list[np.ndarray], rng: np.random.Generator
) -> np.ndarray:
    """Resample each observed cell independently, preserving its original n."""
    means = np.empty((N_BOOT, len(groups)), dtype=float)
    for cell_index, values in enumerate(groups):
        indices = rng.integers(0, len(values), size=(N_BOOT, len(values)))
        means[:, cell_index] = values[indices].mean(axis=1)
    return means


def factorial_sensitivity(
    data: pd.DataFrame, scenario: str, seed: int
) -> pd.DataFrame:
    data = data.copy()
    data["Cell"] = [
        CELLS.index((int(a), int(b), int(c))) + 1
        for a, b, c in zip(data["A"], data["B"], data["C"])
    ]
    counts = data["Cell"].value_counts().reindex(range(1, 9), fill_value=0)
    if counts.eq(0).any():
        raise ValueError(f"{scenario}: pelo menos uma célula está vazia.")

    groups = [
        data.loc[data["Cell"].eq(cell), "Delta_GPA"].to_numpy(dtype=float)
        for cell in range(1, 9)
    ]
    means = np.asarray([group.mean() for group in groups])
    signs = effect_signs()
    model = smf.ols("Delta_GPA ~ A * B * C", data=data).fit()
    model_hc3 = smf.ols("Delta_GPA ~ A * B * C", data=data).fit(
        cov_type="HC3", use_t=True
    )
    covariance = model_hc3.cov_params()
    bootstrap_means = bootstrap_cell_means(groups, np.random.default_rng(seed))
    bootstrap_effects = bootstrap_means @ signs / 4
    parameter_names = list(model.params.index)
    critical_value = stats.t.ppf(0.975, df=model.df_resid)
    rows = []

    for effect_index, effect in enumerate(EFFECTS):
        parameter = effect if len(effect) == 1 else ":".join(effect)
        position = parameter_names.index(parameter)
        estimate = float(signs[:, effect_index] @ means / 4)
        coefficient_contrast = float(2 * model.params.iloc[position])
        if not np.isclose(estimate, coefficient_contrast, atol=1e-10):
            raise AssertionError(
                f"{scenario}: contraste e coeficiente divergem para {effect}."
            )
        standard_error = float(2 * np.sqrt(covariance.iloc[position, position]))
        t_statistic = estimate / standard_error
        boot = bootstrap_effects[:, effect_index]
        rows.append(
            {
                "cenario": scenario,
                "n": len(data),
                "n_celula_min": int(counts.min()),
                "n_celula_max": int(counts.max()),
                "n_celulas_yates": ";".join(str(int(n)) for n in counts),
                "efeito": effect,
                "estimativa": estimate,
                "ep_hc3": standard_error,
                "p_hc3": float(
                    2 * stats.t.sf(abs(t_statistic), df=model.df_resid)
                ),
                "ic95_hc3_inferior": estimate - critical_value * standard_error,
                "ic95_hc3_superior": estimate + critical_value * standard_error,
                "ic95_bootstrap_inferior": float(np.quantile(boot, 0.025)),
                "ic95_bootstrap_superior": float(np.quantile(boot, 0.975)),
            }
        )
    result = pd.DataFrame(rows)
    result["p_hc3_holm_cenario"] = multipletests(
        result["p_hc3"], method="holm"
    )[1]
    return result


def main() -> None:
    if not CSV_PATH.is_file():
        raise FileNotFoundError(f"Dataset não encontrado: {CSV_PATH}")

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_FIG_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", context="notebook")

    source = pd.read_csv(CSV_PATH)
    required = {
        "Student_ID",
        "Major_Category",
        "Year_of_Study",
        "Primary_Use_Case",
        "Anxiety_Level_During_Exams",
        "Traditional_Study_Hours",
        "Pre_Semester_GPA",
        "Post_Semester_GPA",
    }
    missing_columns = required.difference(source.columns)
    if missing_columns:
        raise ValueError(f"Colunas obrigatórias ausentes: {sorted(missing_columns)}")
    if source[list(required)].isna().any().any():
        missing_counts = source[list(required)].isna().sum()
        raise ValueError(
            "Valores ausentes nas variáveis necessárias: "
            f"{missing_counts[missing_counts > 0].to_dict()}"
        )
    if source["Student_ID"].duplicated().any():
        raise ValueError("Student_ID duplicado na base de entrada.")
    numeric_columns = [
        "Anxiety_Level_During_Exams",
        "Traditional_Study_Hours",
        "Pre_Semester_GPA",
        "Post_Semester_GPA",
    ]
    if not np.isfinite(source[numeric_columns].to_numpy(dtype=float)).all():
        raise ValueError("Há valores não finitos nas variáveis numéricas necessárias.")
    if not source["Pre_Semester_GPA"].between(0, 4).all():
        raise ValueError("Pre_Semester_GPA fora da faixa [0, 4].")
    if not source["Post_Semester_GPA"].between(0, 4).all():
        raise ValueError("Post_Semester_GPA fora da faixa [0, 4].")
    if not source["Anxiety_Level_During_Exams"].between(1, 10).all():
        raise ValueError("Anxiety_Level_During_Exams fora da faixa [1, 10].")
    if source["Traditional_Study_Hours"].lt(0).any():
        raise ValueError("Traditional_Study_Hours contém valores negativos.")

    cohort = source.loc[
        source["Major_Category"].eq("STEM")
        & source["Year_of_Study"].eq("Junior")
    ].copy()
    cohort["Delta_GPA"] = (
        cohort["Post_Semester_GPA"] - cohort["Pre_Semester_GPA"]
    )
    cohort["A"] = np.where(
        cohort["Primary_Use_Case"].isin(PASSIVE_USE_CASES), 1, -1
    )
    anxiety_cut = float(cohort["Anxiety_Level_During_Exams"].median())
    study_cut = float(cohort["Traditional_Study_Hours"].median())
    cohort["B"] = np.where(
        cohort["Anxiety_Level_During_Exams"] > anxiety_cut, 1, -1
    )
    cohort["C"] = np.where(cohort["Traditional_Study_Hours"] > study_cut, 1, -1)
    cohort["Cell"] = [
        CELLS.index((int(a), int(b), int(c))) + 1
        for a, b, c in zip(cohort["A"], cohort["B"], cohort["C"])
    ]

    if cohort.empty or cohort["Cell"].nunique() != 8:
        raise ValueError("O recorte não contém observações em todas as oito células.")

    grouped = {
        index: cohort.loc[
            cohort["Cell"].eq(index), "Delta_GPA"
        ].to_numpy(dtype=float)
        for index in range(1, 9)
    }
    groups = [grouped[index] for index in range(1, 9)]
    cell_means = np.asarray([values.mean() for values in groups])
    signs = effect_signs()
    effects_observed = signs.T @ cell_means / 4

    # Saturated factorial model: each fitted value is the observed cell mean.
    model_data = cohort.copy()
    model = smf.ols("Delta_GPA ~ A * B * C", data=model_data).fit()
    model_hc3 = smf.ols("Delta_GPA ~ A * B * C", data=model_data).fit(
        cov_type="HC3", use_t=True
    )
    if not np.allclose(model.params.to_numpy(), model_hc3.params.to_numpy()):
        raise AssertionError("Os ajustes OLS e HC3 produziram coeficientes diferentes.")
    if not np.allclose(model.fittedvalues.to_numpy(), model_data.groupby("Cell")[
        "Delta_GPA"
    ].transform("mean").to_numpy(), atol=1e-10):
        raise AssertionError("O modelo fatorial não reproduziu as médias das células.")

    sst = float(((cohort["Delta_GPA"] - cohort["Delta_GPA"].mean()) ** 2).sum())
    sse = float(np.square(model.resid).sum())
    ssr = sst - sse
    if not np.isclose(sst, ssr + sse, rtol=1e-10, atol=1e-10):
        raise AssertionError("A decomposição SST = SSR + SSE não fechou.")

    cell_table = (
        cohort.groupby("Cell", sort=True)
        .agg(
            n=("Delta_GPA", "size"),
            media_delta_gpa=("Delta_GPA", "mean"),
            mediana_delta_gpa=("Delta_GPA", "median"),
            dp_delta_gpa=("Delta_GPA", "std"),
            variancia_delta_gpa=("Delta_GPA", "var"),
            q1_delta_gpa=("Delta_GPA", lambda x: x.quantile(0.25)),
            q3_delta_gpa=("Delta_GPA", lambda x: x.quantile(0.75)),
            minimo_delta_gpa=("Delta_GPA", "min"),
            maximo_delta_gpa=("Delta_GPA", "max"),
            proporcao_delta_negativo=("Delta_GPA", lambda x: (x < 0).mean()),
            proporcao_gpa_pos_teto=("Post_Semester_GPA", lambda x: x.eq(4).mean()),
            sse_celula=("Delta_GPA", lambda x: ((x - x.mean()) ** 2).sum()),
        )
        .reset_index()
    )
    cell_table["Yates"] = list(YATES)
    cell_table["A"] = [cell[0] for cell in CELLS]
    cell_table["B"] = [cell[1] for cell in CELLS]
    cell_table["C"] = [cell[2] for cell in CELLS]
    cell_table["ep_media_delta_gpa"] = (
        cell_table["dp_delta_gpa"] / np.sqrt(cell_table["n"])
    )
    cell_table["fracao_sse"] = cell_table["sse_celula"] / sse
    if not np.isclose(cell_table["fracao_sse"].sum(), 1, atol=1e-12):
        raise AssertionError("As frações de SSE por célula não somam 1.")
    cell_table.to_csv(DATA_DIR / "celulas_yates.csv", index=False)

    bootstrap_means = bootstrap_cell_means(
        groups, np.random.default_rng(SEED)
    )
    bootstrap_effects = bootstrap_means @ signs / 4

    parameter_names = list(model.params.index)
    covariance = model_hc3.cov_params()
    critical_value = stats.t.ppf(0.975, df=model.df_resid)
    effect_rows = []
    for effect_index, effect in enumerate(EFFECTS):
        parameter = effect if len(effect) == 1 else ":".join(effect)
        if parameter not in parameter_names:
            raise AssertionError(f"Termo fatorial ausente no modelo: {parameter}")
        position = parameter_names.index(parameter)
        estimate = float(2 * model.params.iloc[position])
        standard_error = float(2 * np.sqrt(covariance.iloc[position, position]))
        t_statistic = estimate / standard_error
        p_value = float(2 * stats.t.sf(abs(t_statistic), df=model.df_resid))
        hc3_low = estimate - critical_value * standard_error
        hc3_high = estimate + critical_value * standard_error
        boot = bootstrap_effects[:, effect_index]
        effect_rows.append(
            {
                "efeito": effect,
                "estimativa_contraste": float(effects_observed[effect_index]),
                "estimativa_2x_coeficiente": estimate,
                "ep_hc3": standard_error,
                "t_hc3": t_statistic,
                "gl_residuo": int(model.df_resid),
                "p_hc3": p_value,
                "ic95_hc3_inferior": hc3_low,
                "ic95_hc3_superior": hc3_high,
                "ic95_bootstrap_inferior": float(np.quantile(boot, 0.025)),
                "ic95_bootstrap_superior": float(np.quantile(boot, 0.975)),
                "dp_bootstrap": float(np.std(boot, ddof=1)),
            }
        )
    effects_table = pd.DataFrame(effect_rows)
    effects_table["p_hc3_holm"] = multipletests(
        effects_table["p_hc3"], method="holm"
    )[1]
    effects_table["ic_bootstrap_exclui_zero"] = (
        (effects_table["ic95_bootstrap_inferior"] > 0)
        | (effects_table["ic95_bootstrap_superior"] < 0)
    )
    effects_table.to_csv(DATA_DIR / "efeitos_hc3_bootstrap.csv", index=False)

    grand_mean = float(cohort["Delta_GPA"].mean())
    decomposition = pd.DataFrame(
        [
            {
                "n": len(cohort),
                "gl_total": len(cohort) - 1,
                "gl_modelo": int(model.df_model),
                "gl_residuo": int(model.df_resid),
                "media_global_delta_gpa": grand_mean,
                "sst_centrada": sst,
                "ssr_modelo_completo": ssr,
                "sse_residual": sse,
                "r2": float(model.rsquared),
                "fracao_residual_sst": sse / sst,
                "erro_quadratico_medio_residual": sse / model.df_resid,
            }
        ]
    )
    decomposition.to_csv(DATA_DIR / "decomposicao_global.csv", index=False)

    marginal_rows = []
    for factor in ("A", "B", "C"):
        for level in (-1, 1):
            mask = cohort[factor].eq(level)
            cell_indices = [
                i
                for i, cell in enumerate(CELLS)
                if cell[("A", "B", "C").index(factor)] == level
            ]
            marginal_rows.append(
                {
                    "fator": factor,
                    "nivel": level,
                    "rotulo": (
                        "passivo" if factor == "A" and level == 1
                        else "ativo" if factor == "A"
                        else "alto" if level == 1
                        else "baixo"
                    ),
                    "n": int(mask.sum()),
                    "media_ponderada_alunos": float(
                        cohort.loc[mask, "Delta_GPA"].mean()
                    ),
                    "media_igualmente_ponderada_celulas": float(
                        cell_means[cell_indices].mean()
                    ),
                    "n_celulas": len(cell_indices),
                }
            )
    pd.DataFrame(marginal_rows).to_csv(
        DATA_DIR / "medias_marginais_ponderadas_vs_balanceadas.csv",
        index=False,
    )

    conditional_rows = []
    for b_level, b_label in ((-1, "ansiedade_baixa"), (1, "ansiedade_alta")):
        cell_pairs = [
            (CELLS.index((-1, b_level, c)), CELLS.index((1, b_level, c)))
            for c in (-1, 1)
        ]
        observed = float(
            np.mean(
                [
                    cell_means[passive_index] - cell_means[active_index]
                    for active_index, passive_index in cell_pairs
                ]
            )
        )
        boot = np.mean(
            [
                bootstrap_means[:, passive_index]
                - bootstrap_means[:, active_index]
                for active_index, passive_index in cell_pairs
            ],
            axis=0,
        )
        conditional_rows.append(
            {
                "nivel_B": b_level,
                "rotulo_B": b_label,
                "contraste_passivo_menos_ativo": observed,
                "ic95_bootstrap_inferior": float(np.quantile(boot, 0.025)),
                "ic95_bootstrap_superior": float(np.quantile(boot, 0.975)),
            }
        )
    pd.DataFrame(conditional_rows).to_csv(
        DATA_DIR / "contrastes_condicionais_AB.csv", index=False
    )

    quartile_data = cohort.copy()
    quartile_cuts: dict[str, tuple[float, float]] = {}
    for factor, variable in (
        ("B", "Anxiety_Level_During_Exams"),
        ("C", "Traditional_Study_Hours"),
    ):
        q1, q3 = cohort[variable].quantile([0.25, 0.75])
        quartile_cuts[factor] = (float(q1), float(q3))
        values = cohort[variable]
        quartile_data[factor] = np.where(
            values.lt(q1), -1, np.where(values.ge(q3), 1, 0)
        )
    quartile_data = quartile_data.loc[
        quartile_data["B"].ne(0) & quartile_data["C"].ne(0)
    ].copy()

    direct_only_data = cohort.copy()
    direct_only_data["A"] = np.where(
        direct_only_data["Primary_Use_Case"].eq("Direct_Answer_Generation"),
        1,
        -1,
    )

    sensitivity_tables = [
        factorial_sensitivity(cohort, "mediana_dois_usos_passivos", SEED),
        factorial_sensitivity(quartile_data, "quartis_extremos", SEED + 1),
        factorial_sensitivity(direct_only_data, "mediana_apenas_direct_answer", SEED + 2),
    ]
    sensitivity = pd.concat(sensitivity_tables, ignore_index=True)
    sensitivity.to_csv(DATA_DIR / "sensibilidade_fatorial.csv", index=False)

    ancova = smf.ols(
        "Delta_GPA ~ A * B * C + Pre_Semester_GPA", data=cohort
    ).fit()
    ancova_hc3 = smf.ols(
        "Delta_GPA ~ A * B * C + Pre_Semester_GPA", data=cohort
    ).fit(cov_type="HC3", use_t=True)
    ancova_covariance = ancova_hc3.cov_params()
    ancova_critical = stats.t.ppf(0.975, df=ancova.df_resid)
    ancova_rows = []
    for effect in EFFECTS:
        parameter = effect if len(effect) == 1 else ":".join(effect)
        position = list(ancova.params.index).index(parameter)
        estimate = float(2 * ancova.params.iloc[position])
        standard_error = float(
            2 * np.sqrt(ancova_covariance.iloc[position, position])
        )
        t_statistic = estimate / standard_error
        ancova_rows.append(
            {
                "efeito": effect,
                "estimativa_ajustada": estimate,
                "ep_hc3": standard_error,
                "t_hc3": t_statistic,
                "p_hc3": float(
                    2 * stats.t.sf(abs(t_statistic), df=ancova.df_resid)
                ),
                "ic95_hc3_inferior": estimate - ancova_critical * standard_error,
                "ic95_hc3_superior": estimate + ancova_critical * standard_error,
            }
        )
    ancova_effects = pd.DataFrame(ancova_rows)
    ancova_effects["p_hc3_holm"] = multipletests(
        ancova_effects["p_hc3"], method="holm"
    )[1]
    ancova_effects.to_csv(DATA_DIR / "ancova_efeitos_hc3.csv", index=False)
    pre_position = list(ancova.params.index).index("Pre_Semester_GPA")
    pre_slope = float(ancova.params.iloc[pre_position])
    pre_slope_se = float(
        np.sqrt(ancova_covariance.iloc[pre_position, pre_position])
    )
    pd.DataFrame(
        [
            {
                "n": len(cohort),
                "coeficiente_pre_gpa": pre_slope,
                "ep_hc3": pre_slope_se,
                "p_hc3": float(
                    ancova_hc3.t_test(
                        np.eye(len(ancova.params))[pre_position], use_t=True
                    ).pvalue
                ),
                "r2_ancova": float(ancova.rsquared),
            }
        ]
    ).to_csv(DATA_DIR / "ancova_covariavel_pre_gpa.csv", index=False)

    continuous_data = cohort.copy()
    continuous_data["Anxiety_c"] = (
        continuous_data["Anxiety_Level_During_Exams"]
        - continuous_data["Anxiety_Level_During_Exams"].mean()
    )
    continuous_data["Study_c"] = (
        continuous_data["Traditional_Study_Hours"]
        - continuous_data["Traditional_Study_Hours"].mean()
    )
    continuous_model = smf.ols(
        "Delta_GPA ~ A * Anxiety_c + Study_c", data=continuous_data
    ).fit()
    continuous_hc3 = smf.ols(
        "Delta_GPA ~ A * Anxiety_c + Study_c", data=continuous_data
    ).fit(cov_type="HC3", use_t=True)
    continuous_covariance = continuous_hc3.cov_params()
    continuous_critical = stats.t.ppf(0.975, df=continuous_model.df_resid)
    continuous_terms = ("A", "Anxiety_c", "Study_c", "A:Anxiety_c")
    continuous_rows = []
    for term in continuous_terms:
        position = list(continuous_model.params.index).index(term)
        multiplier = 2 if term in ("A", "A:Anxiety_c") else 1
        estimate = float(multiplier * continuous_model.params.iloc[position])
        standard_error = float(
            multiplier * np.sqrt(continuous_covariance.iloc[position, position])
        )
        t_statistic = estimate / standard_error
        continuous_rows.append(
            {
                "termo": term,
                "estimativa_na_escala_interpretavel": estimate,
                "multiplicador_contraste_A": multiplier,
                "ep_hc3": standard_error,
                "t_hc3": t_statistic,
                "p_hc3": float(
                    2
                    * stats.t.sf(
                        abs(t_statistic), df=continuous_model.df_resid
                    )
                ),
                "ic95_hc3_inferior": estimate
                - continuous_critical * standard_error,
                "ic95_hc3_superior": estimate
                + continuous_critical * standard_error,
            }
        )
    continuous_effects = pd.DataFrame(continuous_rows)
    continuous_effects["p_hc3_holm"] = multipletests(
        continuous_effects["p_hc3"], method="holm"
    )[1]
    continuous_effects.to_csv(
        DATA_DIR / "regressao_continua_hc3.csv", index=False
    )

    pd.DataFrame(
        [
            {
                "especificacao": "fatorial_binario_saturado",
                "n": len(cohort),
                "r2": float(model.rsquared),
                "formula": "Delta_GPA ~ A * B * C",
            },
            {
                "especificacao": "continua_sem_covariavel_pre",
                "n": len(cohort),
                "r2": float(continuous_model.rsquared),
                "formula": "Delta_GPA ~ A * Anxiety_c + Study_c",
            },
            {
                "especificacao": "fatorial_com_ANCOVA_pre",
                "n": len(cohort),
                "r2": float(ancova.rsquared),
                "formula": "Delta_GPA ~ A * B * C + Pre_Semester_GPA",
            },
        ]
    ).to_csv(DATA_DIR / "comparacao_especificacoes_r2.csv", index=False)

    pearson_corr = cohort["Pre_Semester_GPA"].corr(
        cohort["Delta_GPA"], method="pearson"
    )
    spearman_corr = cohort["Pre_Semester_GPA"].corr(
        cohort["Delta_GPA"], method="spearman"
    )
    pd.DataFrame(
        [
            {
                "associacao": "Pearson",
                "correlacao_pre_gpa_delta": pearson_corr,
            },
            {
                "associacao": "Spearman",
                "correlacao_pre_gpa_delta": spearman_corr,
            },
        ]
    ).to_csv(DATA_DIR / "associacao_pre_gpa_delta.csv", index=False)

    residuals = np.asarray(model.resid, dtype=float)
    fitted = np.asarray(model.fittedvalues, dtype=float)
    shapiro = stats.shapiro(residuals)
    brown_forsythe = stats.levene(*groups, center="median")
    influence = model.get_influence()
    influence_summary = pd.DataFrame(
        {
            "Student_ID": cohort["Student_ID"].to_numpy(),
            "Cell": cohort["Cell"].to_numpy(),
            "Yates": cohort["Cell"].map(dict(enumerate(YATES, start=1))).to_numpy(),
            "Delta_GPA": cohort["Delta_GPA"].to_numpy(),
            "ajustado": fitted,
            "residuo": residuals,
            "residuo_studentizado": influence.resid_studentized_internal,
            "alavancagem": influence.hat_matrix_diag,
            "cook_distance": influence.cooks_distance[0],
        }
    )
    influence_summary.nlargest(20, "cook_distance").to_csv(
        DATA_DIR / "20_observacoes_maior_influencia.csv", index=False
    )

    diagnostics = pd.DataFrame(
        [
            {
                "n": len(cohort),
                "shapiro_residuos_w": float(shapiro.statistic),
                "shapiro_residuos_p": float(shapiro.pvalue),
                "brown_forsythe_f": float(brown_forsythe.statistic),
                "brown_forsythe_p": float(brown_forsythe.pvalue),
                "assimetria_residuos": float(stats.skew(residuals, bias=False)),
                "curtose_excesso_residuos": float(
                    stats.kurtosis(residuals, fisher=True, bias=False)
                ),
                "proporcao_post_gpa_teto": float(
                    cohort["Post_Semester_GPA"].eq(4).mean()
                ),
                "limiar_cook_4_sobre_n": 4 / len(cohort),
                "n_cook_acima_4_sobre_n": int(
                    (influence.cooks_distance[0] > 4 / len(cohort)).sum()
                ),
                "max_alavancagem": float(influence.hat_matrix_diag.max()),
            }
        ]
    )
    diagnostics.to_csv(DATA_DIR / "diagnosticos_modelo.csv", index=False)

    flow = pd.DataFrame(
        [
            {
                "n_base": len(source),
                "n_stem_junior": len(cohort),
                "n_analisado": len(cohort),
                "passivo_n": int(cohort["A"].eq(1).sum()),
                "ativo_n": int(cohort["A"].eq(-1).sum()),
                "ansiedade_mediana": anxiety_cut,
                "horas_estudo_mediana": study_cut,
                "regra_ansiedade": "B=+1 se ansiedade > mediana; caso contrário -1",
                "regra_estudo": "C=+1 se horas > mediana; caso contrário -1",
                "regra_IA": (
                    "A=+1 para Copywriting/Drafting ou Direct_Answer_Generation"
                ),
            }
        ]
    )
    flow.to_csv(DATA_DIR / "fluxo_e_regras.csv", index=False)
    cohort[
        [
            "Student_ID",
            "A",
            "B",
            "C",
            "Cell",
            "Primary_Use_Case",
            "Anxiety_Level_During_Exams",
            "Traditional_Study_Hours",
            "Pre_Semester_GPA",
            "Post_Semester_GPA",
            "Delta_GPA",
        ]
    ].to_csv(DATA_DIR / "dados_fatoriais.csv", index=False)

    metadata = pd.DataFrame(
        [
            {"chave": "versao_entrega", "valor": VERSION_NAME},
            {"chave": "arquivo_csv", "valor": str(CSV_PATH.relative_to(ROOT))},
            {"chave": "sha256_csv", "valor": sha256_file(CSV_PATH)},
            {"chave": "data_execucao", "valor": datetime.now().astimezone().isoformat()},
            {"chave": "python", "valor": platform.python_version()},
            {"chave": "numpy", "valor": np.__version__},
            {"chave": "pandas", "valor": pd.__version__},
            {"chave": "scipy", "valor": scipy.__version__},
            {"chave": "statsmodels", "valor": statsmodels.__version__},
            {"chave": "matplotlib", "valor": matplotlib.__version__},
            {"chave": "seaborn", "valor": sns.__version__},
            {"chave": "seed_bootstrap", "valor": SEED},
            {"chave": "n_bootstrap", "valor": N_BOOT},
            {"chave": "seed_sensibilidade_quartis", "valor": SEED + 1},
            {"chave": "seed_sensibilidade_uso_ia", "valor": SEED + 2},
            {
                "chave": "cortes_quartis_ansiedade",
                "valor": f"Q1<{quartile_cuts['B'][0]:g}; Q3>={quartile_cuts['B'][1]:g}",
            },
            {
                "chave": "cortes_quartis_estudo_horas",
                "valor": f"Q1<{quartile_cuts['C'][0]:g}; Q3>={quartile_cuts['C'][1]:g}",
            },
            {"chave": "contraste", "valor": "efeito = soma(sinal * media_celula) / 4"},
            {"chave": "inferencia", "valor": "OLS saturado com covariancia HC3; Holm para sete testes"},
            {"chave": "bootstrap", "valor": "reamostragem estratificada por celula; IC percentil 95%"},
            {
                "chave": "modelos_sensibilidade",
                "valor": (
                    "ANCOVA: Delta_GPA ~ A*B*C + Pre_Semester_GPA; "
                    "continuo: Delta_GPA ~ A*Anxiety_c + Study_c"
                ),
            },
        ]
    )
    metadata.to_csv(DATA_DIR / "metadados_execucao.csv", index=False)

    # Figures share the same cell order and factor coding as the CSV tables.
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))
    sns.histplot(cohort["Delta_GPA"], kde=True, ax=axes[0], color="#2878B5")
    axes[0].set(title="ΔGPA (n=3.279)", xlabel="ΔGPA", ylabel="Alunos")
    sns.histplot(
        cohort["Anxiety_Level_During_Exams"],
        discrete=True,
        ax=axes[1],
        color="#E69F00",
    )
    axes[1].axvline(anxiety_cut, color="black", linestyle="--", label=f"Mediana = {anxiety_cut:g}")
    axes[1].set(title="Ansiedade", xlabel="Nível (1–10)", ylabel="Alunos")
    axes[1].legend()
    sns.histplot(cohort["Traditional_Study_Hours"], kde=True, ax=axes[2], color="#009E73")
    axes[2].axvline(study_cut, color="black", linestyle="--", label=f"Mediana = {study_cut:.2f}")
    axes[2].set(title="Estudo tradicional", xlabel="Horas/semana", ylabel="Alunos")
    axes[2].legend()
    fig.tight_layout()
    save_figure(fig, "01_distribuicoes_e_cortes.png")
    plt.close(fig)

    plot_data = cohort.copy()
    plot_data["Yates"] = plot_data["Cell"].map(
        dict(enumerate(YATES, start=1))
    )
    plot_data["Yates"] = pd.Categorical(
        plot_data["Yates"], categories=YATES, ordered=True
    )
    fig, ax = plt.subplots(figsize=(11, 5))
    sns.boxplot(data=plot_data, x="Yates", y="Delta_GPA", color="#A7C7E7", ax=ax)
    jittered_x = (
        plot_data["Cell"].to_numpy(dtype=float)
        - 1
        + np.random.default_rng(SEED).uniform(-0.18, 0.18, len(plot_data))
    )
    ax.scatter(
        jittered_x,
        plot_data["Delta_GPA"],
        color="#17365D",
        alpha=0.18,
        s=4,
    )
    for index, row in cell_table.iterrows():
        ax.text(index, ax.get_ylim()[0], f"n={int(row['n'])}", ha="center", va="bottom", fontsize=8)
    ax.set(
        title="ΔGPA por célula fatorial (STEM + Junior)",
        xlabel="Célula, ordem de Yates",
        ylabel="ΔGPA = GPA pós − GPA pré",
    )
    fig.tight_layout()
    save_figure(fig, "02_delta_gpa_por_celula.png")
    plt.close(fig)

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))
    sm.qqplot(residuals, line="45", fit=True, ax=axes[0])
    axes[0].set(title="QQ dos resíduos individuais", xlabel="Quantil normal", ylabel="Quantil do resíduo")
    axes[1].scatter(fitted, residuals, alpha=0.25, s=12, color="#2878B5")
    axes[1].axhline(0, color="black", linestyle="--")
    axes[1].set(title="Resíduos vs. ajustados", xlabel="Valor ajustado (média da célula)", ylabel="Resíduo")
    sns.histplot(residuals, kde=True, ax=axes[2], color="#009E73")
    axes[2].set(title="Distribuição dos resíduos", xlabel="Resíduo", ylabel="Alunos")
    fig.tight_layout()
    save_figure(fig, "03_diagnosticos_residuos.png")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 4.5))
    plot_data["residuo"] = residuals
    sns.boxplot(data=plot_data, x="Yates", y="residuo", color="#E5E5E5", ax=ax)
    jittered_x = (
        plot_data["Cell"].to_numpy(dtype=float)
        - 1
        + np.random.default_rng(SEED + 1).uniform(-0.18, 0.18, len(plot_data))
    )
    ax.scatter(
        jittered_x,
        plot_data["residuo"],
        color="#2878B5",
        alpha=0.25,
        s=4,
    )
    ax.axhline(0, color="black", linestyle="--")
    ax.set(title="Resíduos individuais por célula", xlabel="Célula, ordem de Yates", ylabel="Resíduo")
    fig.tight_layout()
    save_figure(fig, "04_residuos_por_celula.png")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 5))
    plotted = effects_table.iloc[::-1].reset_index(drop=True)
    positions = np.arange(len(plotted))
    ax.errorbar(
        plotted["estimativa_contraste"],
        positions,
        xerr=[
            plotted["estimativa_contraste"] - plotted["ic95_bootstrap_inferior"],
            plotted["ic95_bootstrap_superior"] - plotted["estimativa_contraste"],
        ],
        fmt="o",
        color="#2878B5",
        capsize=4,
    )
    ax.axvline(0, color="black", linestyle="--")
    ax.set_yticks(positions, plotted["efeito"])
    ax.set(title="Contrastes fatoriais e IC bootstrap nominal de 95%", xlabel="Efeito em pontos de ΔGPA")
    fig.tight_layout()
    save_figure(fig, "05_efeitos_ic_bootstrap.png")
    plt.close(fig)

    fig, axes = plt.subplots(1, 3, figsize=(14, 4.5))
    for ax, pair in zip(axes, (("A", "B"), ("A", "C"), ("B", "C"))):
        factor, other = pair
        remaining = ({"A", "B", "C"} - {factor, other}).pop()
        for other_level in (-1, 1):
            other_level_label = {
                "A": {-1: "Ativo", 1: "Passivo"},
                "B": {-1: "Baixa", 1: "Alta"},
                "C": {-1: "Baixo", 1: "Alto"},
            }[other][other_level]
            y_values = []
            for factor_level in (-1, 1):
                coordinates = {factor: factor_level, other: other_level}
                y_values.append(
                    np.mean(
                        [
                            cell_means[
                                CELLS.index(
                                    tuple(
                                        coordinates.get(name, remaining_level)
                                        for name in ("A", "B", "C")
                                    )
                                )
                            ]
                            for remaining_level in (-1, 1)
                        ]
                    )
                )
            ax.plot(
                (-1, 1),
                y_values,
                marker="o",
                label=f"{other}: {other_level_label}",
            )
        factor_level_labels = {
            "A": {-1: "Ativo", 1: "Passivo"},
            "B": {-1: "Baixa", 1: "Alta"},
            "C": {-1: "Baixo", 1: "Alto"},
        }[factor]
        ax.set_xticks(
            (-1, 1),
            [factor_level_labels[-1], factor_level_labels[1]],
        )
        ax.set(title=f"Interação {factor} × {other}", xlabel=fator_label(factor), ylabel="Média observada de ΔGPA")
        ax.legend()
    fig.tight_layout()
    save_figure(fig, "06_interacoes_exploratorias.png")
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    axes[0].bar(YATES, cell_table["dp_delta_gpa"], color="#2878B5")
    axes[0].set(
        title="Desvio-padrão dentro das células",
        xlabel="Célula, ordem de Yates",
        ylabel="DP de ΔGPA",
    )
    axes[1].bar(
        YATES, 100 * cell_table["fracao_sse"], color="#E69F00"
    )
    axes[1].set(
        title="Contribuição de cada célula à SSE",
        xlabel="Célula, ordem de Yates",
        ylabel="Percentual da SSE total",
    )
    fig.tight_layout()
    save_figure(fig, "07_dispersao_vs_sse.png")
    plt.close(fig)

    scenario_labels = {
        "mediana_dois_usos_passivos": "Mediana (2 usos passivos)",
        "quartis_extremos": "Quartis extremos",
        "mediana_apenas_direct_answer": "Apenas resposta direta",
    }
    fig, ax = plt.subplots(figsize=(10, 5.5))
    offsets = np.linspace(-0.2, 0.2, len(scenario_labels))
    for offset, (scenario, label) in zip(offsets, scenario_labels.items()):
        subset = sensitivity.loc[sensitivity["cenario"].eq(scenario)].set_index(
            "efeito"
        ).reindex(EFFECTS)
        positions = np.arange(len(EFFECTS)) + offset
        estimates = subset["estimativa"].to_numpy()
        ax.errorbar(
            estimates,
            positions,
            xerr=[
                estimates - subset["ic95_bootstrap_inferior"].to_numpy(),
                subset["ic95_bootstrap_superior"].to_numpy() - estimates,
            ],
            fmt="o",
            capsize=3,
            label=label,
        )
    ax.axvline(0, color="black", linestyle="--")
    ax.set_yticks(np.arange(len(EFFECTS)), EFFECTS)
    ax.set(
        title="Sensibilidade dos contrastes fatoriais (IC bootstrap 95%)",
        xlabel="Efeito em pontos de ΔGPA",
        ylabel="Efeito",
    )
    ax.legend()
    fig.tight_layout()
    save_figure(fig, "08_sensibilidade_fatorial.png")
    plt.close(fig)

    print(f"Base: {len(source):,}; STEM + Junior: {len(cohort):,}")
    print(f"Cortes: ansiedade > {anxiety_cut:g}; estudo > {study_cut:.2f} h/semana")
    print(f"SST={sst:.6f}; SSR={ssr:.6f}; SSE={sse:.6f}; R²={model.rsquared:.6f}")
    print(effects_table[["efeito", "estimativa_contraste", "p_hc3", "p_hc3_holm"]].to_string(index=False))
    print(f"Saídas gravadas em: {OUTPUT}")


def fator_label(factor: str) -> str:
    return {
        "A": "Modo de uso da IA",
        "B": "Ansiedade",
        "C": "Horas de estudo",
    }[factor]


if __name__ == "__main__":
    main()
