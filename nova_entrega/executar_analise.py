"""
Script de Análise Exploratória e Estatística com Guardrails Visuais
Dataset: ai_student_impact_dataset.csv
Destino: /home/wagner/pcc170/nova_entrega

GUARDRAILS APLICADOS NA GERAÇÃO DE GRÁFICOS:
1. Geração estritamente individual (1 gráfico/figura por arquivo, sem subplots compostos).
2. Legendas sempre posicionadas explicitamente FORA da área dos gráficos (bbox_to_anchor com loc='upper left' ou similar).
"""

import os
import json
import numpy as np
import pandas as pd
import scipy.stats as stats
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.lines as mlines
import seaborn as sns

os.environ['MPLCONFIGDIR'] = '/tmp/mplconfig'
os.makedirs('/tmp/mplconfig', exist_ok=True)
sns.set_theme(style='whitegrid', font_scale=1.05)

CSV_PATH = '/home/wagner/pcc170/csv/ai_student_impact_dataset.csv'
OUTPUT_DIR = '/home/wagner/pcc170/nova_entrega'
IMG_DIR = os.path.join(OUTPUT_DIR, 'figures')
os.makedirs(IMG_DIR, exist_ok=True)

print("Carregando dataset...")
df = pd.read_csv(CSV_PATH)

# Métricas Derivadas
df['GPA_Delta'] = df['Post_Semester_GPA'] - df['Pre_Semester_GPA']
df['Total_Study_Time'] = df['Weekly_GenAI_Hours'] + df['Traditional_Study_Hours']
df['GenAI_Ratio'] = df['Weekly_GenAI_Hours'] / (df['Total_Study_Time'] + 1e-6)

numerical_cols = df.select_dtypes(include=[np.number]).columns.tolist()
categorical_cols = df.select_dtypes(include=['object', 'bool', 'str']).columns.tolist()

# Sumários Estatísticos
stats_summary = {}
for col in numerical_cols:
    data = df[col].dropna()
    stats_summary[col] = {
        'count': int(len(data)),
        'mean': float(data.mean()),
        'std': float(data.std()),
        'median': float(data.median()),
        'iqr': float(data.quantile(0.75) - data.quantile(0.25)),
        'min': float(data.min()),
        'max': float(data.max()),
        'skewness': float(stats.skew(data)),
        'kurtosis': float(stats.kurtosis(data))
    }

cat_summary = {}
for col in categorical_cols:
    val_counts = df[col].value_counts(normalize=True).to_dict()
    val_counts_raw = df[col].value_counts().to_dict()
    cat_summary[col] = {
        'counts': {str(k): int(v) for k, v in val_counts_raw.items()},
        'proportions': {str(k): round(float(v), 4) for k, v in val_counts.items()}
    }

# Testes Estatísticos
t_stat_gpa, p_val_gpa = stats.ttest_rel(df['Post_Semester_GPA'], df['Pre_Semester_GPA'])
wilcoxon_gpa = stats.wilcoxon(df['Post_Semester_GPA'], df['Pre_Semester_GPA'])

major_groups = [group['GPA_Delta'].values for _, group in df.groupby('Major_Category')]
anova_major = stats.f_oneway(*major_groups)
kruskal_major = stats.kruskal(*major_groups)

burnout_groups_dep = [group['Perceived_AI_Dependency'].values for _, group in df.groupby('Burnout_Risk_Level')]
kruskal_burnout_dep = stats.kruskal(*burnout_groups_dep)

burnout_groups_anx = [group['Anxiety_Level_During_Exams'].values for _, group in df.groupby('Burnout_Risk_Level')]
kruskal_burnout_anx = stats.kruskal(*burnout_groups_anx)

burnout_groups_ai_hours = [group['Weekly_GenAI_Hours'].values for _, group in df.groupby('Burnout_Risk_Level')]
kruskal_burnout_hours = stats.kruskal(*burnout_groups_ai_hours)

contingency_use_burnout = pd.crosstab(df['Primary_Use_Case'], df['Burnout_Risk_Level'])
chi2_use_burnout, p_chi2_use_burnout, _, _ = stats.chi2_contingency(contingency_use_burnout)

contingency_pol_burnout = pd.crosstab(df['Institutional_Policy'], df['Burnout_Risk_Level'])
chi2_pol_burnout, p_chi2_pol_burnout, _, _ = stats.chi2_contingency(contingency_pol_burnout)

corr_matrix_pearson = df[numerical_cols].corr(method='pearson')

# Agrupamento por Quartil de Uso de IA
df['AI_Usage_Tier'] = pd.qcut(df['Weekly_GenAI_Hours'], q=4, labels=['Baixo (Q1)', 'Médio-Baixo (Q2)', 'Médio-Alto (Q3)', 'Intensivo (Q4)'])
tier_analysis = df.groupby('AI_Usage_Tier')[['GPA_Delta', 'Skill_Retention_Score', 'Anxiety_Level_During_Exams', 'Perceived_AI_Dependency', 'Traditional_Study_Hours']].mean().to_dict()

hypothesis_tests = {
    'Pre_vs_Post_GPA_ttest': {'t_stat': float(t_stat_gpa), 'p_value': float(p_val_gpa)},
    'Pre_vs_Post_GPA_wilcoxon': {'stat': float(wilcoxon_gpa.statistic), 'p_value': float(wilcoxon_gpa.pvalue)},
    'GPA_Delta_by_Major_ANOVA': {'F_stat': float(anova_major.statistic), 'p_value': float(anova_major.pvalue)},
    'GPA_Delta_by_Major_Kruskal': {'H_stat': float(kruskal_major.statistic), 'p_value': float(kruskal_major.pvalue)},
    'AI_Dependency_by_Burnout_Kruskal': {'H_stat': float(kruskal_burnout_dep.statistic), 'p_value': float(kruskal_burnout_dep.pvalue)},
    'Anxiety_by_Burnout_Kruskal': {'H_stat': float(kruskal_burnout_anx.statistic), 'p_value': float(kruskal_burnout_anx.pvalue)},
    'GenAI_Hours_by_Burnout_Kruskal': {'H_stat': float(kruskal_burnout_hours.statistic), 'p_value': float(kruskal_burnout_hours.pvalue)},
    'Chi2_UseCase_vs_Burnout': {'chi2': float(chi2_use_burnout), 'p_value': float(p_chi2_use_burnout)},
    'Chi2_Policy_vs_Burnout': {'chi2': float(chi2_pol_burnout), 'p_value': float(p_chi2_pol_burnout)}
}

full_stats = {
    'total_records': len(df),
    'missing_values': df.isnull().sum().to_dict(),
    'duplicates': int(df.duplicated().sum()),
    'numerical_summary': stats_summary,
    'categorical_summary': cat_summary,
    'hypothesis_tests': hypothesis_tests,
    'tier_analysis': tier_analysis
}

with open(os.path.join(OUTPUT_DIR, 'analise_estatistica_dados.json'), 'w', encoding='utf-8') as f:
    json.dump(full_stats, f, indent=2, ensure_ascii=False)

print("Dados e estatísticas exportados.")

# ==============================================================================
# GERAÇÃO DE GRÁFICOS COM GUARDRAILS:
# Guardrail 1: Cada gráfico gerado em sua própria figura (100% individual)
# Guardrail 2: Legendas 100% fora da área dos gráficos (bbox_to_anchor externo)
# ==============================================================================
print("Iniciando geração de gráficos com guardrails estritos...")

# GRÁFICO 1: Matriz de Correlação de Pearson
fig, ax = plt.subplots(figsize=(9, 7))
mask = np.triu(np.ones_like(corr_matrix_pearson, dtype=bool))
sns.heatmap(corr_matrix_pearson, mask=mask, annot=True, fmt='.2f', cmap='vlag', vmin=-1, vmax=1, square=True,
            cbar_kws={'label': 'Coeficiente de Pearson (r)', 'shrink': 0.8}, ax=ax)
ax.set_title('1. Matriz de Correlação Linear de Pearson', fontsize=13, weight='bold', pad=15)
plt.savefig(os.path.join(IMG_DIR, '01_matriz_correlacao.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 01_matriz_correlacao.png")

# GRÁFICO 2: Comparação de Densidade GPA Pré vs Pós-Semestre
fig, ax = plt.subplots(figsize=(9, 5.5))
sns.kdeplot(df['Pre_Semester_GPA'], ax=ax, fill=True, label='Pré-Semestre', color='#1f77b4', alpha=0.4)
sns.kdeplot(df['Post_Semester_GPA'], ax=ax, fill=True, label='Pós-Semestre', color='#2ca02c', alpha=0.4)
ax.set_title('2. Comparação de Distribuição: GPA Pré vs Pós-Semestre', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('GPA (Escala 0.0 a 4.0)')
ax.set_ylabel('Densidade Estimada (KDE)')
# Legenda Fora
ax.legend(title='Momento Acadêmico', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)
plt.savefig(os.path.join(IMG_DIR, '02_densidade_pre_vs_post_gpa.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 02_densidade_pre_vs_post_gpa.png")

# GRÁFICO 3: Distribuição da Variação de GPA (GPA_Delta)
fig, ax = plt.subplots(figsize=(9, 5.5))
sns.histplot(df['GPA_Delta'], kde=True, ax=ax, color='#9467bd', bins=40, stat='density')
ax.axvline(0, color='red', linestyle='--', linewidth=1.5, label='Sem Variação (Delta = 0)')
ax.axvline(df['GPA_Delta'].mean(), color='darkgreen', linestyle='-', linewidth=2, 
           label=f'Média (+{df["GPA_Delta"].mean():.3f})')
ax.set_title('3. Distribuição do Ganho Acadêmico (Delta GPA = Pós - Pré)', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Delta GPA')
ax.set_ylabel('Densidade')
# Legenda Fora
ax.legend(title='Métricas de Referência', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)
plt.savefig(os.path.join(IMG_DIR, '03_distribuicao_delta_gpa.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 03_distribuicao_delta_gpa.png")

# GRÁFICO 4: Horas Semanais de GenAI por Dependência Percebida
fig, ax = plt.subplots(figsize=(9.5, 5.5))
sns.boxplot(data=df, x='Perceived_AI_Dependency', y='Weekly_GenAI_Hours',
            color='#4575b4', ax=ax)
ax.set_title('4. Carga Semanal de GenAI por Nível de Dependência Percebida', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Nível de Dependência Percebida de IA (Escala 1 a 10)')
ax.set_ylabel('Horas Semanais de GenAI')
dep_patch = mpatches.Patch(color='#4575b4', label='Horas de Uso por Nível')
ax.legend(handles=[dep_patch], title='Indicador', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)
plt.savefig(os.path.join(IMG_DIR, '04_genai_horas_por_dependencia.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 04_genai_horas_por_dependencia.png")

# GRÁFICO 5: Horas Semanais de GenAI por Nível de Risco de Burnout
fig, ax = plt.subplots(figsize=(8.5, 5.5))
burnout_colors = {'Low': '#2ca02c', 'Medium': '#ff7f0e', 'High': '#d62728'}
sns.boxplot(data=df, x='Burnout_Risk_Level', y='Weekly_GenAI_Hours', order=['Low', 'Medium', 'High'],
            palette=burnout_colors, ax=ax)
ax.set_title('5. Carga Semanal de GenAI por Nível de Risco de Burnout', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Nível de Risco de Burnout')
ax.set_ylabel('Horas Semanais de GenAI')
burnout_patches = [mpatches.Patch(color=color, label=level) for level, color in burnout_colors.items()]
ax.legend(handles=burnout_patches, title='Risco de Burnout', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)
plt.savefig(os.path.join(IMG_DIR, '05_genai_horas_por_burnout.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 05_genai_horas_por_burnout.png")

# GRÁFICO 6: Score de Retenção de Habilidades por Caso de Uso Principal
fig, ax = plt.subplots(figsize=(10, 5.5))
use_case_order = df.groupby('Primary_Use_Case')['Skill_Retention_Score'].median().sort_values().index
palette_crest = sns.color_palette('crest', n_colors=len(use_case_order))
color_map_use_case = dict(zip(use_case_order, palette_crest))
sns.boxplot(data=df, x='Primary_Use_Case', y='Skill_Retention_Score', order=use_case_order,
            palette=color_map_use_case, ax=ax)
ax.set_title('6. Retenção de Habilidades por Caso de Uso Principal da IA', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Caso de Uso Principal')
ax.set_ylabel('Score de Retenção de Habilidades (0 - 100)')
ax.tick_params(axis='x', rotation=25)
use_case_patches = [mpatches.Patch(color=color_map_use_case[uc], label=uc) for uc in use_case_order]
ax.legend(handles=use_case_patches, title='Casos de Uso', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)
plt.savefig(os.path.join(IMG_DIR, '06_retencao_por_caso_de_uso.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 06_retencao_por_caso_de_uso.png")

# GRÁFICO 7: Delta GPA por Domínio de Prompt Engineering
fig, ax = plt.subplots(figsize=(9, 5.5))
order_skills = ['Beginner', 'Intermediate', 'Advanced']
palette_skills = {'Beginner': '#66c2a5', 'Intermediate': '#fc8d62', 'Advanced': '#8da0cb'}
sns.violinplot(data=df, x='Prompt_Engineering_Skill', y='GPA_Delta', order=order_skills,
               palette=palette_skills, inner='quartile', ax=ax)
ax.axhline(0, color='gray', linestyle='--', linewidth=1)
ax.set_title('7. Variação no GPA (Delta) por Domínio em Engenharia de Prompt', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Nível de Habilidade em Prompt')
ax.set_ylabel('Delta GPA (Pós - Pré)')
skill_patches = [mpatches.Patch(color=col, label=lvl) for lvl, col in palette_skills.items()]
ax.legend(handles=skill_patches, title='Nível de Habilidade', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)
plt.savefig(os.path.join(IMG_DIR, '07_delta_gpa_prompt_skill.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 07_delta_gpa_prompt_skill.png")

# GRÁFICO 8: Proporção de Risco de Burnout por Política Institucional (%)
fig, ax = plt.subplots(figsize=(9.5, 5.5))
policy_burnout = pd.crosstab(df['Institutional_Policy'], df['Burnout_Risk_Level'], normalize='index')[['Low', 'Medium', 'High']] * 100
policy_burnout.plot(kind='bar', stacked=True, ax=ax, colormap='Spectral', edgecolor='black')
ax.set_title('8. Composição do Risco de Burnout por Política Institucional (%)', fontsize=13, weight='bold', pad=15)
ax.set_ylabel('Frequência Relativa (%)')
ax.set_xlabel('Política Institucional')
ax.tick_params(axis='x', rotation=20)
ax.legend(title='Risco de Burnout', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)
plt.savefig(os.path.join(IMG_DIR, '08_burnout_por_politica.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 08_burnout_por_politica.png")

# GRÁFICO 9: Dependência Média de IA por Política Institucional
fig, ax = plt.subplots(figsize=(9, 5.5))
policies = df['Institutional_Policy'].unique().tolist()
palette_magma = sns.color_palette('magma', n_colors=len(policies))
color_map_policy = dict(zip(policies, palette_magma))
sns.barplot(data=df, x='Institutional_Policy', y='Perceived_AI_Dependency',
            palette=color_map_policy, ax=ax, errorbar='ci')
ax.set_title('9. Dependência Média de IA por Tipo de Política Institucional', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Política Institucional')
ax.set_ylabel('Dependência Média Percebida (1 a 10)')
ax.tick_params(axis='x', rotation=20)
pol_patches = [mpatches.Patch(color=color_map_policy[p], label=p) for p in policies]
ax.legend(handles=pol_patches, title='Política Institucional', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)
plt.savefig(os.path.join(IMG_DIR, '09_dependencia_media_por_politica.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 09_dependencia_media_por_politica.png")

# GRÁFICO 10: Retenção por Quartil de Uso de IA
fig, ax = plt.subplots(figsize=(9.5, 5.5))
sns.lineplot(data=df, x='AI_Usage_Tier', y='Skill_Retention_Score', marker='o', color='#1f77b4',
             linewidth=2.5, label='Retenção Média (0-100)', ax=ax)
ax.set_title('10. Impacto dos Quartis de Uso de IA na Retenção de Habilidades', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Faixa de Intensidade de Uso Semanal de IA (Quartis)')
ax.set_ylabel('Score Médio de Retenção de Habilidades')
ax.legend(title='Métrica Analisada', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)
plt.savefig(os.path.join(IMG_DIR, '10_retencao_por_quartil_uso_ia.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 10_retencao_por_quartil_uso_ia.png")

print("Todos os 10 gráficos individuais foram gerados com sucesso e guardrails respeitados.")
