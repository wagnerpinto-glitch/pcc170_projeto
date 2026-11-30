"""Estatísticas descritivas do uso principal de IA em STEM/Junior."""

from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent
DATASET = ROOT.parent / "csv" / "ai_student_impact_dataset.csv"
OUTPUT = ROOT / "tabela_modo_uso_ia_stem_junior.csv"


def main():
    df = pd.read_csv(DATASET)
    sub = df.loc[
        (df["Major_Category"] == "STEM") & (df["Year_of_Study"] == "Junior")
    ].copy()
    required = [
        "Student_ID", "Primary_Use_Case", "Pre_Semester_GPA", "Post_Semester_GPA",
        "Weekly_GenAI_Hours", "Traditional_Study_Hours", "Skill_Retention_Score",
    ]
    if sub.empty:
        raise ValueError("Não há registros STEM/Junior na base.")
    if sub[required].isna().any().any():
        raise ValueError("Há valores ausentes nas variáveis necessárias à análise.")
    if sub["Student_ID"].duplicated().any():
        raise ValueError("Há identificadores de alunos duplicados no recorte.")

    sub["delta_gpa"] = sub["Post_Semester_GPA"] - sub["Pre_Semester_GPA"]
    table = sub.groupby("Primary_Use_Case").agg(
        alunos=("Student_ID", "size"),
        gpa_pre_media=("Pre_Semester_GPA", "mean"),
        gpa_pos_media=("Post_Semester_GPA", "mean"),
        delta_gpa_media=("delta_gpa", "mean"),
        delta_gpa_dp=("delta_gpa", "std"),
        delta_gpa_mediana=("delta_gpa", "median"),
        delta_gpa_q1=("delta_gpa", lambda s: s.quantile(0.25)),
        delta_gpa_q3=("delta_gpa", lambda s: s.quantile(0.75)),
        delta_gpa_negativo_pct=("delta_gpa", lambda s: 100 * (s < 0).mean()),
        genai_horas_media=("Weekly_GenAI_Hours", "mean"),
        genai_horas_mediana=("Weekly_GenAI_Hours", "median"),
        estudo_horas_media=("Traditional_Study_Hours", "mean"),
        retencao_media=("Skill_Retention_Score", "mean"),
        gpa_pos_teto_pct=("Post_Semester_GPA", lambda s: 100 * (s == 4).mean()),
    )
    table.insert(1, "percentual", 100 * table["alunos"] / len(sub))
    table.sort_values("alunos", ascending=False).to_csv(OUTPUT, float_format="%.6f")
    print(f"STEM/Junior: {len(sub)} alunos; tabela salva em {OUTPUT}")
    print(table.sort_values("alunos", ascending=False).round(3).to_string())


if __name__ == "__main__":
    main()
