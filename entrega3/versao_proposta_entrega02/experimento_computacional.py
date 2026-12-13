#!/usr/bin/env python3
"""Run the blocked 2^3 predictive experiment for PCC170 Entrega 3."""

from __future__ import annotations

import hashlib
import json
import platform
import time
from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")


from matplotlib.figure import Figure
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy
import sklearn
import statsmodels
import statsmodels.formula.api as smf
from scipy import stats
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.linear_model import Ridge
from statsmodels.stats.multitest import multipletests


ROOT = Path(__file__).resolve().parents[2]
VERSION_ROOT = Path(__file__).resolve().parent
VERSION_NAME = VERSION_ROOT.name
CSV_PATH = ROOT / "csv" / "ai_student_impact_dataset.csv"
OUTPUT = VERSION_ROOT / "experimento_computacional"
DATA_DIR = OUTPUT / "dados"
FIG_DIR = OUTPUT / "figuras"
REPORT_FIG_DIR = VERSION_ROOT / "Relatorio_Latex" / "figuras"
REPORT_FIG_PREFIX = "comp_"


def save_figure(fig: Figure, filename: str) -> None:
    fig.savefig(FIG_DIR / filename, dpi=180)
    fig.savefig(REPORT_FIG_DIR / f"{REPORT_FIG_PREFIX}{filename}", dpi=180)

SEED = 42
N_BLOCKS = 10
FINAL_TEST_SIZE = 0.10
WITHIN_BLOCK_TEST_SIZE = 0.20
N_BOOT = 5_000
TIE_TOLERANCE = 0.01
RIDGE_ALPHA = 1.0
RF_PARAMETERS = {
    "n_estimators": 300,
    "max_depth": None,
    "min_samples_leaf": 5,
    "max_features": 1.0,
    "bootstrap": True,
    "n_jobs": 1,
}

FACTORIAL_CELLS = [
    (a, b, c)
    for c in (-1, 1)
    for b in (-1, 1)
    for a in (-1, 1)
]
EFFECTS = ("A", "B", "C", "AB", "AC", "BC", "ABC")
NUMERIC_BASE = ["Pre_Semester_GPA"]
AI_COLUMN = "Primary_Use_Case"
CONTEXT_COLUMNS = [
    "Anxiety_Level_During_Exams",
    "Traditional_Study_Hours",
]
REQUIRED_COLUMNS = {
    "Student_ID",
    "Major_Category",
    "Year_of_Study",
    "Pre_Semester_GPA",
    "Primary_Use_Case",
    "Anxiety_Level_During_Exams",
    "Traditional_Study_Hours",
    "Post_Semester_GPA",
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def hash_ids(values: pd.Series) -> str:
    canonical = "\n".join(sorted(str(value) for value in values))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def make_configuration_id(a: int, b: int, c: int) -> str:
    algorithm = "rf" if a == 1 else "ridge"
    return f"{algorithm}_ai{int(b == 1)}_context{int(c == 1)}"


def make_configuration_label(a: int, b: int, c: int) -> str:
    algorithm = "Random Forest" if a == 1 else "Ridge"
    ai = "IA +" if b == 1 else "IA −"
    context = "ansiedade/estudo +" if c == 1 else "ansiedade/estudo −"
    return f"{algorithm}; {ai}; {context}"


def effect_sign_matrix() -> np.ndarray:
    return np.asarray(
        [
            (a, b, c, a * b, a * c, b * c, a * b * c)
            for a, b, c in FACTORIAL_CELLS
        ],
        dtype=float,
    )


def load_cohort() -> tuple[pd.DataFrame, pd.DataFrame]:
    if not CSV_PATH.is_file():
        raise FileNotFoundError(f"Dataset não encontrado: {CSV_PATH}")

    source = pd.read_csv(CSV_PATH)
    missing_columns = REQUIRED_COLUMNS.difference(source.columns)
    if missing_columns:
        raise ValueError(f"Colunas obrigatórias ausentes: {sorted(missing_columns)}")
    if source[list(REQUIRED_COLUMNS)].isna().any().any():
        missing_counts = source[list(REQUIRED_COLUMNS)].isna().sum()
        raise ValueError(
            "Valores ausentes nas variáveis necessárias: "
            f"{missing_counts[missing_counts > 0].to_dict()}"
        )
    if source["Student_ID"].duplicated().any():
        raise ValueError("Student_ID duplicado na base de entrada.")

    numeric = [
        "Pre_Semester_GPA",
        "Post_Semester_GPA",
        "Anxiety_Level_During_Exams",
        "Traditional_Study_Hours",
    ]
    if not np.isfinite(source[numeric].to_numpy(dtype=float)).all():
        raise ValueError("Há valores não finitos nas variáveis numéricas.")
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
    if cohort.empty or cohort["Student_ID"].nunique() != len(cohort):
        raise ValueError("Coorte STEM + Junior vazia ou com IDs não únicos.")
    return source, cohort


def build_pipeline(
    a: int, b: int, c: int, random_state: int
) -> Pipeline:
    algorithm = "RandomForest" if a == 1 else "Ridge"
    numeric_columns = NUMERIC_BASE + (CONTEXT_COLUMNS if c == 1 else [])
    categorical_columns = [AI_COLUMN] if b == 1 else []

    transformers: list[tuple[str, object, list[str]]] = [
        (
            "numeric",
            StandardScaler() if algorithm == "Ridge" else "passthrough",
            numeric_columns,
        )
    ]
    if categorical_columns:
        transformers.append(
            (
                "categorical",
                OneHotEncoder(handle_unknown="ignore"),
                categorical_columns,
            )
        )
    preprocessor = ColumnTransformer(transformers, remainder="drop")

    if algorithm == "Ridge":
        regressor = Ridge(alpha=RIDGE_ALPHA)
    else:
        regressor = RandomForestRegressor(
            **RF_PARAMETERS,
            random_state=random_state,
        )
    return Pipeline(
        [
            ("preprocessor", preprocessor),
            ("regressor", regressor),
        ]
    )


def calculate_metrics(actual: np.ndarray, predicted: np.ndarray) -> dict[str, float]:
    prediction_error = predicted - actual
    return {
        "rmse": float(np.sqrt(mean_squared_error(actual, predicted))),
        "mae": float(mean_absolute_error(actual, predicted)),
        "bias_pred_menos_real": float(np.mean(prediction_error)),
        "r2": float(r2_score(actual, predicted)),
    }


def build_splits(
    cohort: pd.DataFrame,
) -> tuple[
    pd.DataFrame,
    pd.DataFrame,
    dict[int, tuple[pd.DataFrame, pd.DataFrame]],
    pd.DataFrame,
    pd.DataFrame,
    pd.DataFrame,
]:
    development, final_test = train_test_split(
        cohort,
        test_size=FINAL_TEST_SIZE,
        random_state=SEED,
        shuffle=True,
    )
    development = development.reset_index(drop=True)
    final_test = final_test.reset_index(drop=True)

    block_rng = np.random.default_rng(SEED + 1)
    permuted = development.iloc[
        block_rng.permutation(len(development))
    ].reset_index(drop=True)
    block_indices = np.array_split(np.arange(len(permuted)), N_BLOCKS)
    block_frames = [permuted.iloc[indices].copy() for indices in block_indices]

    block_splits: dict[int, tuple[pd.DataFrame, pd.DataFrame]] = {}
    assignments = [
        pd.DataFrame(
            {
                "Student_ID": final_test["Student_ID"],
                "particao": "teste_final",
                "bloco": pd.NA,
            }
        )
    ]
    block_rows = []
    category_rows = []
    all_block_ids: list[object] = []

    for block_id, block in enumerate(block_frames, start=1):
        block = block.copy()
        block_seed = SEED + 100 + block_id
        train, validation = train_test_split(
            block,
            test_size=WITHIN_BLOCK_TEST_SIZE,
            random_state=block_seed,
            shuffle=True,
        )
        train = train.copy()
        validation = validation.copy()
        block_splits[block_id] = (train, validation)
        all_block_ids.extend(block["Student_ID"].tolist())

        validation_categories = set(validation[AI_COLUMN].astype(str))
        train_categories = set(train[AI_COLUMN].astype(str))
        unseen_categories = sorted(validation_categories - train_categories)
        block_rows.append(
            {
                "bloco": block_id,
                "n_bloco": len(block),
                "n_treino": len(train),
                "n_validacao": len(validation),
                "semente_divisao": block_seed,
                "sha256_ids_treino": hash_ids(train["Student_ID"]),
                "sha256_ids_validacao": hash_ids(validation["Student_ID"]),
                "categorias_IA_treino": len(train_categories),
                "categorias_validacao_ausentes_no_treino": "|".join(
                    unseen_categories
                ),
                "n_categorias_validacao_ausentes_no_treino": len(
                    unseen_categories
                ),
            }
        )
        assignments.extend(
            [
                pd.DataFrame(
                    {
                        "Student_ID": train["Student_ID"],
                        "particao": "treino",
                        "bloco": block_id,
                    }
                ),
                pd.DataFrame(
                    {
                        "Student_ID": validation["Student_ID"],
                        "particao": "validacao",
                        "bloco": block_id,
                    }
                ),
            ]
        )
        for role, frame in (
            ("treino", train),
            ("validacao", validation),
        ):
            for category in sorted(cohort[AI_COLUMN].astype(str).unique()):
                category_rows.append(
                    {
                        "particao": role,
                        "bloco": block_id,
                        "categoria_IA": category,
                        "n": int(frame[AI_COLUMN].astype(str).eq(category).sum()),
                    }
                )

    if set(final_test["Student_ID"]) & set(development["Student_ID"]):
        raise AssertionError("Há sobreposição entre desenvolvimento e teste final.")
    if len(set(all_block_ids)) != len(all_block_ids):
        raise AssertionError("Há sobreposição entre blocos de estudantes.")
    if set(all_block_ids) != set(development["Student_ID"]):
        raise AssertionError("Os blocos não cobrem exatamente o desenvolvimento.")
    for block_id, (train, validation) in block_splits.items():
        if set(train["Student_ID"]) & set(validation["Student_ID"]):
            raise AssertionError(f"Sobreposição treino/validação no bloco {block_id}.")

    for category in sorted(cohort[AI_COLUMN].astype(str).unique()):
        category_rows.append(
            {
                "particao": "teste_final",
                "bloco": pd.NA,
                "categoria_IA": category,
                "n": int(final_test[AI_COLUMN].astype(str).eq(category).sum()),
            }
        )

    return (
        development,
        final_test,
        block_splits,
        pd.concat(assignments, ignore_index=True),
        pd.DataFrame(block_rows),
        pd.DataFrame(category_rows),
    )


def create_design(block_splits: dict[int, tuple[pd.DataFrame, pd.DataFrame]]) -> pd.DataFrame:
    rows = []
    for block_id, (train, validation) in block_splits.items():
        for a, b, c in FACTORIAL_CELLS:
            config_id = make_configuration_id(a, b, c)
            rows.append(
                {
                    "bloco": block_id,
                    "config_id": config_id,
                    "configuracao": make_configuration_label(a, b, c),
                    "A_code": a,
                    "B_code": b,
                    "C_code": c,
                    "algoritmo": "Random Forest" if a == 1 else "Ridge",
                    "inclui_uso_IA": b == 1,
                    "inclui_ansiedade_estudo": c == 1,
                    "familias_opcionais": int(b == 1) + int(c == 1),
                    "n_treino": len(train),
                    "n_validacao": len(validation),
                    "semente_modelo": SEED + 5_000 + block_id,
                    "seed_ridge_aplicavel": False,
                    "seed_random_forest_aplicavel": a == 1,
                    "parametros": json.dumps(
                        {"alpha": RIDGE_ALPHA}
                        if a == -1
                        else RF_PARAMETERS,
                        sort_keys=True,
                    ),
                    "colunas_numericas": "|".join(
                        NUMERIC_BASE + (CONTEXT_COLUMNS if c == 1 else [])
                    ),
                    "colunas_categoricas": AI_COLUMN if b == 1 else "",
                    "sha256_ids_treino": hash_ids(train["Student_ID"]),
                    "sha256_ids_validacao": hash_ids(validation["Student_ID"]),
                }
            )

    design = pd.DataFrame(rows)
    schedule_rng = np.random.default_rng(SEED + 2)
    schedule = schedule_rng.permutation(len(design)) + 1
    design["ordem_execucao"] = schedule
    if len(design) != N_BLOCKS * len(FACTORIAL_CELLS):
        raise AssertionError("O manifesto não contém 80 ajustes.")
    return design


def factorial_contrasts(results: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    signs = effect_sign_matrix()
    block_effects = []
    for block_id in sorted(results["bloco"].unique()):
        block_results = results.loc[results["bloco"].eq(block_id)].copy()
        block_results["cell_order"] = (
            ((block_results["C_code"] + 1) // 2) * 4
            + ((block_results["B_code"] + 1) // 2) * 2
            + (block_results["A_code"] + 1) // 2
        )
        block_results = block_results.sort_values("cell_order")
        if len(block_results) != 8:
            raise AssertionError(f"Bloco {block_id} não possui oito configurações.")
        values = block_results["rmse"].to_numpy(dtype=float)
        estimates = signs.T @ values / 4
        for effect, estimate in zip(EFFECTS, estimates):
            block_effects.append(
                {
                    "bloco": block_id,
                    "efeito": effect,
                    "contraste_rmse": float(estimate),
                }
            )

    by_block = pd.DataFrame(block_effects)
    rows = []
    df = N_BLOCKS - 1
    critical = stats.t.ppf(0.975, df=df)
    for effect in EFFECTS:
        values = by_block.loc[
            by_block["efeito"].eq(effect), "contraste_rmse"
        ].to_numpy(dtype=float)
        mean = float(np.mean(values))
        standard_deviation = float(np.std(values, ddof=1))
        standard_error = standard_deviation / np.sqrt(len(values))
        t_statistic = mean / standard_error if standard_error else np.inf
        rows.append(
            {
                "efeito": effect,
                "n_blocos": len(values),
                "media_contraste_rmse": mean,
                "dp_contraste_blocos": standard_deviation,
                "ep_media": standard_error,
                "t": t_statistic,
                "gl": df,
                "p_bicaudal": float(2 * stats.t.sf(abs(t_statistic), df=df)),
                "ic95_t_inferior": mean - critical * standard_error,
                "ic95_t_superior": mean + critical * standard_error,
            }
        )
    contrasts = pd.DataFrame(rows)
    contrasts["p_holm_7_efeitos"] = multipletests(
        contrasts["p_bicaudal"], method="holm"
    )[1]
    return contrasts, by_block


def select_configuration(
    summary: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.Series]:
    selection = summary.copy()
    minimum = float(selection["rmse_medio"].min())
    selection["delta_rmse_vs_minimo"] = selection["rmse_medio"] - minimum
    selection["dentro_tolerancia_0_01"] = (
        selection["delta_rmse_vs_minimo"] <= TIE_TOLERANCE + 1e-12
    )
    selection["prioridade_algoritmo"] = np.where(
        selection["A_code"].eq(-1), 0, 1
    )
    selection["prioridade_familias"] = (
        selection["B_code"].eq(1).astype(int)
        + selection["C_code"].eq(1).astype(int)
    )
    candidates = selection.loc[selection["dentro_tolerancia_0_01"]].sort_values(
        [
            "prioridade_algoritmo",
            "prioridade_familias",
            "rmse_medio",
        ],
        kind="stable",
    )
    selected_id = str(candidates.iloc[0]["config_id"])
    selection["selecionada"] = selection["config_id"].eq(selected_id)
    selection["regra"] = (
        "RMSE médio mínimo; empate até 0,01: Ridge, menos famílias opcionais, "
        "menor RMSE"
    )
    return selection, selection.loc[selection["selecionada"]].iloc[0]


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_FIG_DIR.mkdir(parents=True, exist_ok=True)

    _, cohort = load_cohort()
    (
        development,
        final_test,
        block_splits,
        assignments,
        block_manifest,
        category_counts,
    ) = build_splits(cohort)
    design = create_design(block_splits)

    result_rows = []
    prediction_frames = []
    for row in design.sort_values("ordem_execucao").to_dict(orient="records"):
        block_id = int(row["bloco"])
        config_id = str(row["config_id"])
        configuration = str(row["configuracao"])
        a, b, c = int(row["A_code"]), int(row["B_code"]), int(row["C_code"])
        model_seed = int(row["semente_modelo"])
        train, validation = block_splits[block_id]
        feature_columns = NUMERIC_BASE + (CONTEXT_COLUMNS if c == 1 else [])
        if b == 1:
            feature_columns += [AI_COLUMN]
        model = build_pipeline(
            a,
            b,
            c,
            random_state=model_seed,
        )
        start = time.perf_counter()
        model.fit(train[feature_columns], train["Delta_GPA"])
        fit_seconds = time.perf_counter() - start

        actual = validation["Delta_GPA"].to_numpy(dtype=float)
        predicted = np.asarray(
            model.predict(validation[feature_columns]), dtype=float
        )
        metrics = calculate_metrics(actual, predicted)
        result_rows.append(
            {
                "bloco": block_id,
                "config_id": config_id,
                "configuracao": configuration,
                "A_code": a,
                "B_code": b,
                "C_code": c,
                "algoritmo": str(row["algoritmo"]),
                "n_treino": len(train),
                "n_validacao": len(validation),
                "semente_modelo": model_seed,
                "fit_segundos": fit_seconds,
                **metrics,
            }
        )
        prediction_frames.append(
            pd.DataFrame(
                {
                    "bloco": block_id,
                    "config_id": config_id,
                    "Student_ID": validation["Student_ID"].to_numpy(),
                    "gpa_delta_real": actual,
                    "gpa_delta_previsto": predicted,
                    "residuo_real_menos_previsto": actual - predicted,
                }
            )
        )

    results = pd.DataFrame(result_rows)
    if len(results) != 80 or results.duplicated(["bloco", "config_id"]).any():
        raise AssertionError("A execução não gerou exatamente 80 ajustes únicos.")
    if not np.isfinite(results[["rmse", "mae", "bias_pred_menos_real", "r2"]]).all().all():
        raise ValueError("Métrica não finita em uma ou mais execuções.")

    results["config_id"] = pd.Categorical(
        results["config_id"],
        categories=design["config_id"].drop_duplicates().tolist(),
        ordered=True,
    )
    summary = (
        results.groupby(
            [
                "config_id",
                "configuracao",
                "A_code",
                "B_code",
                "C_code",
                "algoritmo",
            ],
            observed=True,
            sort=False,
        )
        .agg(
            n_blocos=("bloco", "nunique"),
            rmse_medio=("rmse", "mean"),
            rmse_dp=("rmse", "std"),
            rmse_ep=("rmse", lambda values: values.std(ddof=1) / np.sqrt(len(values))),
            mae_medio=("mae", "mean"),
            bias_medio=("bias_pred_menos_real", "mean"),
            r2_medio=("r2", "mean"),
        )
        .reset_index()
    )
    if not summary["n_blocos"].eq(N_BLOCKS).all():
        raise AssertionError("Cada configuração deve aparecer em todos os blocos.")
    summary.to_csv(DATA_DIR / "resumo_configuracoes.csv", index=False)
    results.to_csv(DATA_DIR / "resultados_por_execucao.csv", index=False)
    pd.concat(prediction_frames, ignore_index=True).to_csv(
        DATA_DIR / "predicoes_validacao.csv", index=False
    )
    design.to_csv(DATA_DIR / "manifesto_execucoes.csv", index=False)
    block_manifest.to_csv(DATA_DIR / "manifesto_blocos.csv", index=False)
    assignments.to_csv(DATA_DIR / "divisao_estudantes.csv", index=False)
    category_counts.to_csv(DATA_DIR / "contagens_categoria_por_particao.csv", index=False)

    contrasts, block_contrasts = factorial_contrasts(results)
    contrasts.to_csv(DATA_DIR / "contrastes_fatoriais.csv", index=False)
    block_contrasts.to_csv(DATA_DIR / "contrastes_por_bloco.csv", index=False)

    rmse_model = smf.ols(
        "rmse ~ C(bloco) + A_code * B_code * C_code",
        data=results,
    ).fit()
    rmse_influence = rmse_model.get_influence()
    residual_table = pd.DataFrame(
        {
            "bloco": results["bloco"].to_numpy(),
            "config_id": results["config_id"].astype(str).to_numpy(),
            "rmse_observado": results["rmse"].to_numpy(),
            "rmse_ajustado": rmse_model.fittedvalues.to_numpy(),
            "residuo_rmse": rmse_model.resid.to_numpy(),
            "residuo_studentizado": rmse_influence.resid_studentized_internal,
            "distancia_cook": rmse_influence.cooks_distance[0],
        }
    )
    residual_table.to_csv(DATA_DIR / "residuos_modelo_rmse.csv", index=False)
    shapiro = stats.shapiro(residual_table["residuo_rmse"])
    brown_forsythe = stats.levene(
        *[
            residual_table.loc[
                residual_table["config_id"].eq(config_id), "residuo_rmse"
            ].to_numpy()
            for config_id in summary["config_id"].astype(str)
        ],
        center="median",
    )
    rmse_diagnostics = pd.DataFrame(
        [
            {
                "n_residuos": len(residual_table),
                "gl_residuais_modelo": int(rmse_model.df_resid),
                "r2_modelo_rmse": float(rmse_model.rsquared),
                "shapiro_w": float(shapiro.statistic),
                "shapiro_p": float(shapiro.pvalue),
                "brown_forsythe_f": float(brown_forsythe.statistic),
                "brown_forsythe_p": float(brown_forsythe.pvalue),
                "assimetria": float(
                    stats.skew(residual_table["residuo_rmse"], bias=False)
                ),
                "curtose_excesso": float(
                    stats.kurtosis(
                        residual_table["residuo_rmse"],
                        fisher=True,
                        bias=False,
                    )
                ),
                "limiar_cook_4_sobre_n": 4 / len(residual_table),
                "n_cook_acima_4_sobre_n": int(
                    (
                        residual_table["distancia_cook"]
                        > 4 / len(residual_table)
                    ).sum()
                ),
            }
        ]
    )
    rmse_diagnostics.to_csv(
        DATA_DIR / "diagnosticos_modelo_rmse.csv", index=False
    )

    selection, selected = select_configuration(summary)
    selection.to_csv(DATA_DIR / "selecao_configuracao.csv", index=False)
    selected_a = int(selected["A_code"])
    selected_b = int(selected["B_code"])
    selected_c = int(selected["C_code"])
    selected_id = str(selected["config_id"])
    final_model_seed = SEED + 99_999
    selected_features = NUMERIC_BASE + (
        CONTEXT_COLUMNS if selected_c == 1 else []
    )
    if selected_b == 1:
        selected_features += [AI_COLUMN]

    final_model = build_pipeline(
        selected_a,
        selected_b,
        selected_c,
        random_state=final_model_seed,
    )
    final_fit_start = time.perf_counter()
    final_model.fit(development[selected_features], development["Delta_GPA"])
    final_fit_seconds = time.perf_counter() - final_fit_start
    final_actual = final_test["Delta_GPA"].to_numpy(dtype=float)
    final_predicted = np.asarray(
        final_model.predict(final_test[selected_features]), dtype=float
    )
    final_metrics = calculate_metrics(final_actual, final_predicted)
    errors = final_predicted - final_actual
    bootstrap_rng = np.random.default_rng(SEED + 10_000)
    bootstrap_indices = bootstrap_rng.integers(
        0, len(final_actual), size=(N_BOOT, len(final_actual))
    )
    bootstrap_rmse = np.sqrt(np.mean(np.square(errors[bootstrap_indices]), axis=1))
    bootstrap_mae = np.mean(np.abs(errors[bootstrap_indices]), axis=1)
    bootstrap_bias = np.mean(errors[bootstrap_indices], axis=1)
    final_test_summary = pd.DataFrame(
        [
            {
                "config_id": selected_id,
                "configuracao": str(selected["configuracao"]),
                "n_desenvolvimento": len(development),
                "n_teste_final": len(final_test),
                "semente_ajuste_final": final_model_seed,
                "fit_segundos": final_fit_seconds,
                **final_metrics,
                "rmse_ic95_boot_inferior": float(
                    np.quantile(bootstrap_rmse, 0.025)
                ),
                "rmse_ic95_boot_superior": float(
                    np.quantile(bootstrap_rmse, 0.975)
                ),
                "mae_ic95_boot_inferior": float(
                    np.quantile(bootstrap_mae, 0.025)
                ),
                "mae_ic95_boot_superior": float(
                    np.quantile(bootstrap_mae, 0.975)
                ),
                "bias_ic95_boot_inferior": float(
                    np.quantile(bootstrap_bias, 0.025)
                ),
                "bias_ic95_boot_superior": float(
                    np.quantile(bootstrap_bias, 0.975)
                ),
                "seed_bootstrap": SEED + 10_000,
                "n_bootstrap": N_BOOT,
                "nota_ic": "IC bootstrap condicional ao modelo ajustado e teste reservado",
            }
        ]
    )
    final_test_summary.to_csv(DATA_DIR / "avaliacao_teste_final.csv", index=False)
    pd.DataFrame(
        {
            "Student_ID": final_test["Student_ID"].to_numpy(),
            "gpa_delta_real": final_actual,
            "gpa_delta_previsto": final_predicted,
            "residuo_real_menos_previsto": final_actual - final_predicted,
        }
    ).to_csv(DATA_DIR / "predicoes_teste_final.csv", index=False)

    diagnostics_qq = stats.probplot(
        residual_table["residuo_rmse"].to_numpy(dtype=float), dist="norm"
    )
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    config_ids = summary["config_id"].astype(str).tolist()
    for _, block in results.groupby("bloco", sort=True):
        block = block.set_index("config_id").reindex(config_ids)
        axes[0].plot(
            np.arange(len(config_ids)),
            block["rmse"],
            color="#AAB2BD",
            alpha=0.55,
            linewidth=0.8,
        )
    axes[0].errorbar(
        np.arange(len(config_ids)),
        summary["rmse_medio"],
        yerr=summary["rmse_dp"],
        fmt="o",
        color="#17365D",
        capsize=4,
        label="Média ± 1 DP entre blocos",
    )
    axes[0].set_xticks(
        np.arange(len(config_ids)),
        [value.replace("_", "\n") for value in config_ids],
        rotation=0,
        fontsize=8,
    )
    axes[0].set(
        title="RMSE de validação por configuração e bloco",
        xlabel="Configuração",
        ylabel="RMSE (pontos de ΔGPA)",
    )
    axes[0].legend()
    axes[1].scatter(
        rmse_model.fittedvalues,
        residual_table["residuo_rmse"],
        color="#2878B5",
        alpha=0.75,
    )
    axes[1].axhline(0, color="black", linestyle="--")
    axes[1].set(
        title="Resíduos do modelo de RMSE",
        xlabel="RMSE ajustado",
        ylabel="Resíduo",
    )
    fig.tight_layout()
    save_figure(fig, "01_rmse_por_configuracao_e_diagnostico.png")
    plt.close(fig)

    contrast_plot = contrasts.iloc[::-1].reset_index(drop=True)
    positions = np.arange(len(contrast_plot))
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.errorbar(
        contrast_plot["media_contraste_rmse"],
        positions,
        xerr=[
            contrast_plot["media_contraste_rmse"]
            - contrast_plot["ic95_t_inferior"],
            contrast_plot["ic95_t_superior"]
            - contrast_plot["media_contraste_rmse"],
        ],
        fmt="o",
        color="#2878B5",
        capsize=4,
    )
    ax.axvline(0, color="black", linestyle="--")
    ax.set_yticks(positions, contrast_plot["efeito"])
    ax.set(
        title="Contrastes pareados no RMSE (IC t de 95%, gl=9)",
        xlabel="Efeito em pontos de RMSE",
        ylabel="Efeito fatorial",
    )
    fig.tight_layout()
    save_figure(fig, "02_contrastes_rmse.png")
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    axes[0].scatter(
        final_actual,
        final_predicted,
        color="#2878B5",
        alpha=0.55,
        s=18,
    )
    limits = [
        min(final_actual.min(), final_predicted.min()),
        max(final_actual.max(), final_predicted.max()),
    ]
    axes[0].plot(limits, limits, color="#D55E00", linestyle="--")
    axes[0].set(
        title=f"Teste reservado: observado vs previsto ({selected_id})",
        xlabel="ΔGPA observado",
        ylabel="ΔGPA previsto",
    )
    axes[1].scatter(
        final_predicted,
        final_actual - final_predicted,
        color="#009E73",
        alpha=0.55,
        s=18,
    )
    axes[1].axhline(0, color="black", linestyle="--")
    axes[1].set(
        title="Resíduos no teste final",
        xlabel="ΔGPA previsto",
        ylabel="Resíduo (real − previsto)",
    )
    fig.tight_layout()
    save_figure(fig, "03_teste_final.png")
    plt.close(fig)

    qq_theoretical, qq_ordered = diagnostics_qq[0]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))
    axes[0].scatter(qq_theoretical, qq_ordered, color="#2878B5", s=18)
    axes[0].plot(
        [qq_theoretical.min(), qq_theoretical.max()],
        [qq_ordered.min(), qq_ordered.max()],
        color="#D55E00",
        linestyle="--",
    )
    axes[0].set(
        title="QQ dos resíduos do modelo de RMSE",
        xlabel="Quantil normal teórico",
        ylabel="Quantil residual",
    )
    axes[1].hist(
        residual_table["residuo_rmse"],
        bins=14,
        color="#009E73",
        alpha=0.8,
    )
    axes[1].set(
        title="Distribuição dos resíduos do modelo de RMSE",
        xlabel="Resíduo (pontos de RMSE)",
        ylabel="Frequência",
    )
    fig.tight_layout()
    save_figure(fig, "04_distribuicao_residuos_rmse.png")
    plt.close(fig)

    metadata = pd.DataFrame(
        [
            {"chave": "versao_entrega", "valor": VERSION_NAME},
            {"chave": "arquivo_csv", "valor": str(CSV_PATH.relative_to(ROOT))},
            {"chave": "sha256_csv", "valor": sha256_file(CSV_PATH)},
            {
                "chave": "data_execucao",
                "valor": datetime.now().astimezone().isoformat(),
            },
            {"chave": "python", "valor": platform.python_version()},
            {"chave": "numpy", "valor": np.__version__},
            {"chave": "pandas", "valor": pd.__version__},
            {"chave": "scipy", "valor": scipy.__version__},
            {"chave": "scikit_learn", "valor": sklearn.__version__},
            {"chave": "statsmodels", "valor": statsmodels.__version__},
            {"chave": "seed_mestre", "valor": SEED},
            {"chave": "seed_teste_final", "valor": SEED},
            {"chave": "seed_alocacao_blocos", "valor": SEED + 1},
            {"chave": "seed_ordem_execucao", "valor": SEED + 2},
            {
                "chave": "seed_divisao_treino_validacao_primeiro_bloco",
                "valor": SEED + 101,
            },
            {"chave": "n_blocos", "valor": N_BLOCKS},
            {"chave": "n_ajustes", "valor": len(results)},
            {
                "chave": "sha256_ids_desenvolvimento",
                "valor": hash_ids(development["Student_ID"]),
            },
            {
                "chave": "sha256_ids_teste_final",
                "valor": hash_ids(final_test["Student_ID"]),
            },
            {"chave": "tamanho_teste_final", "valor": FINAL_TEST_SIZE},
            {"chave": "tamanho_validacao_por_bloco", "valor": WITHIN_BLOCK_TEST_SIZE},
            {"chave": "ridge_alpha", "valor": RIDGE_ALPHA},
            {"chave": "random_forest_parametros", "valor": json.dumps(RF_PARAMETERS)},
            {"chave": "tolerancia_desempate_rmse", "valor": TIE_TOLERANCE},
            {"chave": "seed_ajuste_modelo_primeiro_bloco", "valor": SEED + 5_001},
            {"chave": "seed_ajuste_final", "valor": final_model_seed},
            {"chave": "seed_bootstrap_teste_final", "valor": SEED + 10_000},
            {
                "chave": "regra_desempate",
                "valor": "Ridge; menos familias opcionais; menor RMSE medio",
            },
            {"chave": "n_bootstrap_teste_final", "valor": N_BOOT},
            {
                "chave": "nota_protocolo",
                "valor": (
                    "Aprovação do professor relatada pelo usuário; partições "
                    "disjuntas não provam independência populacional."
                ),
            },
        ]
    )
    metadata.to_csv(DATA_DIR / "metadados_execucao.csv", index=False)

    print(
        f"Coorte STEM + Junior: {len(cohort)}; desenvolvimento: {len(development)}; "
        f"teste final reservado: {len(final_test)}"
    )
    print(
        f"Execuções: {len(results)} ({N_BLOCKS} blocos × 8 configurações); "
        f"configuração selecionada: {selected_id}"
    )
    print(
        f"RMSE médio selecionado: {float(selected['rmse_medio']):.6f}; "
        f"RMSE teste final: {final_metrics['rmse']:.6f} "
        f"(IC95% bootstrap {final_test_summary.iloc[0]['rmse_ic95_boot_inferior']:.6f}, "
        f"{final_test_summary.iloc[0]['rmse_ic95_boot_superior']:.6f})"
    )
    print(f"Saídas gravadas em: {OUTPUT}")


if __name__ == "__main__":
    main()
