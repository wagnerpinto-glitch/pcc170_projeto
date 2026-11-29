"""
Script: Análise Aprofundada da Área STEM Cruzada com Ano de Estudo
Dataset: ai_student_impact_dataset.csv
Destino: /home/wagner/pcc170/nova_entrega

GUARDRAILS APLICADOS:
1. Geração 100% individual (1 gráfico/figura por arquivo).
2. Legendas posicionadas 100% FORA da área útil dos gráficos (bbox_to_anchor externo).
"""

import os
import json
import numpy as np
import pandas as pd
import scipy.stats as stats
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns

os.environ['MPLCONFIGDIR'] = '/tmp/mplconfig'
os.makedirs('/tmp/mplconfig', exist_ok=True)
sns.set_theme(style='whitegrid', font_scale=1.05)

CSV_PATH = '/home/wagner/pcc170/csv/ai_student_impact_dataset.csv'
OUTPUT_DIR = '/home/wagner/pcc170/nova_entrega'
IMG_DIR = os.path.join(OUTPUT_DIR, 'figures')
os.makedirs(IMG_DIR, exist_ok=True)

df = pd.read_csv(CSV_PATH)
df['GPA_Delta'] = df['Post_Semester_GPA'] - df['Pre_Semester_GPA']
df_stem = df[df['Major_Category'] == 'STEM'].copy()

year_order = ['Freshman', 'Sophomore', 'Junior', 'Senior', 'Graduate']

def calc_detailed_stats(series):
    s_clean = series.dropna()
    mode_val = float(s_clean.round(3).mode().iloc[0]) if not s_clean.empty else np.nan
    q1 = float(s_clean.quantile(0.25))
    median = float(s_clean.median())
    q3 = float(s_clean.quantile(0.75))
    return {
        'count': int(len(s_clean)),
        'mean': round(float(s_clean.mean()), 4),
        'std': round(float(s_clean.std()), 4),
        'mode': round(mode_val, 4),
        'min': round(float(s_clean.min()), 4),
        'q1_25': round(q1, 4),
        'median_q2': round(median, 4),
        'q3_75': round(q3, 4),
        'iqr': round(q3 - q1, 4),
        'max': round(float(s_clean.max()), 4),
        'skewness': round(float(stats.skew(s_clean)), 4),
        'kurtosis': round(float(stats.kurtosis(s_clean)), 4)
    }

# 1. Estatísticas Paramétricas e Não Paramétricas de GPA_Delta em STEM por Ano
stem_delta_stats = {}
for year in year_order:
    sub = df_stem[df_stem['Year_of_Study'] == year]
    stem_delta_stats[year] = calc_detailed_stats(sub['GPA_Delta'])

# 2. Outras Variáveis Chave em STEM por Ano
stem_multi_vars = {}
vars_to_analyze = [
    'Weekly_GenAI_Hours', 'Traditional_Study_Hours', 'Perceived_AI_Dependency',
    'Skill_Retention_Score', 'Anxiety_Level_During_Exams', 'Pre_Semester_GPA', 'Post_Semester_GPA'
]

for var in vars_to_analyze:
    stem_multi_vars[var] = {}
    for year in year_order:
        sub = df_stem[df_stem['Year_of_Study'] == year]
        stem_multi_vars[var][year] = {
            'mean': round(float(sub[var].mean()), 3),
            'median': round(float(sub[var].median()), 3),
            'std': round(float(sub[var].std()), 3)
        }

# 3. Testes de Hipótese para STEM
anova_gpa = stats.f_oneway(*[g['GPA_Delta'].values for _, g in df_stem.groupby('Year_of_Study')])
kruskal_gpa = stats.kruskal(*[g['GPA_Delta'].values for _, g in df_stem.groupby('Year_of_Study')])
chi2_burnout = stats.chi2_contingency(pd.crosstab(df_stem['Year_of_Study'], df_stem['Burnout_Risk_Level']))

tests_stem = {
    'ANOVA_GPA_Delta_by_Year': {'F_stat': float(anova_gpa.statistic), 'p_value': float(anova_gpa.pvalue)},
    'Kruskal_GPA_Delta_by_Year': {'H_stat': float(kruskal_gpa.statistic), 'p_value': float(kruskal_gpa.pvalue)},
    'Chi2_Burnout_by_Year': {'chi2_stat': float(chi2_burnout.statistic), 'p_value': float(chi2_burnout.pvalue)}
}

# 4. Distribuições Categóricas em STEM
crosstab_burnout = pd.crosstab(df_stem['Year_of_Study'], df_stem['Burnout_Risk_Level'], normalize='index').reindex(year_order).round(4).to_dict()
crosstab_usecase = pd.crosstab(df_stem['Year_of_Study'], df_stem['Primary_Use_Case'], normalize='index').reindex(year_order).round(4).to_dict()
crosstab_skill = pd.crosstab(df_stem['Year_of_Study'], df_stem['Prompt_Engineering_Skill'], normalize='index').reindex(year_order).round(4).to_dict()

# Salvar JSON
stem_full_report = {
    'total_stem_students': len(df_stem),
    'stem_delta_gpa_by_year': stem_delta_stats,
    'stem_multi_variables_by_year': stem_multi_vars,
    'statistical_tests': tests_stem,
    'crosstab_burnout_percent': crosstab_burnout,
    'crosstab_usecase_percent': crosstab_usecase,
    'crosstab_prompt_skill_percent': crosstab_skill
}

with open(os.path.join(OUTPUT_DIR, 'analise_stem_por_ano.json'), 'w', encoding='utf-8') as f:
    json.dump(stem_full_report, f, indent=2, ensure_ascii=False)

# Salvar tabela CSV
df_stem_delta = pd.DataFrame(stem_delta_stats).T
df_stem_delta.index.name = 'Year_of_Study'
df_stem_delta.to_csv(os.path.join(OUTPUT_DIR, 'tabela_stem_delta_gpa_por_ano.csv'))

# ==============================================================================
# GERAÇÃO DE GRÁFICOS INDIVIDUAIS DE STEM COM GUARDRAILS
# ==============================================================================
print("Gerando gráficos dedicados a STEM por Ano...")

# GRÁFICO 16: Boxplot do Delta GPA em STEM por Ano de Estudo
fig, ax = plt.subplots(figsize=(9, 5.5))
stem_colors = {'Freshman': '#a6cee3', 'Sophomore': '#1f78b4', 'Junior': '#b2df8a', 'Senior': '#33a02c', 'Graduate': '#fb9a99'}
sns.boxplot(data=df_stem, x='Year_of_Study', y='GPA_Delta', order=year_order,
            palette=stem_colors, ax=ax, showmeans=True,
            meanprops={"marker":"o", "markerfacecolor":"white", "markeredgecolor":"black", "markersize":"8"})
ax.axhline(0, color='red', linestyle='--', linewidth=1.2, label='Sem Ganho (Delta = 0)')
ax.set_title('16. Área STEM: Distribuição de Delta GPA por Ano de Estudo', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Ano de Estudo')
ax.set_ylabel('Delta GPA (Pós - Pré)')

year_patches = [mpatches.Patch(color=col, label=y) for y, col in stem_colors.items()]
mean_marker = plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='white', markeredgecolor='black', markersize=8, label='Média (Círculo Branco)')
zero_line = plt.Line2D([0], [0], color='red', linestyle='--', linewidth=1.2, label='Delta = 0')
ax.legend(handles=year_patches + [mean_marker, zero_line], title='Ano / Marcadores', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)

plt.savefig(os.path.join(IMG_DIR, '16_stem_delta_gpa_boxplot_ano.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 16_stem_delta_gpa_boxplot_ano.png")

# GRÁFICO 17: Comparação de Média, Mediana e Moda de Delta GPA em STEM por Ano
fig, ax = plt.subplots(figsize=(9.5, 5.5))
stem_plot_data = pd.DataFrame({
    'Ano': year_order,
    'Média': [stem_delta_stats[y]['mean'] for y in year_order],
    'Mediana (Q2)': [stem_delta_stats[y]['median_q2'] for y in year_order],
    'Moda': [stem_delta_stats[y]['mode'] for y in year_order]
})
stem_melted = stem_plot_data.melt(id_vars='Ano', var_name='Estatística', value_name='Delta_GPA')
sns.barplot(data=stem_melted, x='Ano', y='Delta_GPA', hue='Estatística', palette='magma', ax=ax)
ax.set_title('17. Área STEM: Média, Mediana e Moda de Delta GPA por Ano', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Ano de Estudo')
ax.set_ylabel('Valor de Delta GPA')
ax.legend(title='Estatística', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)

plt.savefig(os.path.join(IMG_DIR, '17_stem_media_mediana_moda_por_ano.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 17_stem_media_mediana_moda_por_ano.png")

# GRÁFICO 18: Densidades Sobrepostas (KDE) de Delta GPA em STEM por Ano
fig, ax = plt.subplots(figsize=(9.5, 5.5))
for y in year_order:
    sub = df_stem[df_stem['Year_of_Study'] == y]
    sns.kdeplot(sub['GPA_Delta'], ax=ax, label=y, color=stem_colors[y], linewidth=2.2)
ax.axvline(0, color='gray', linestyle='--', linewidth=1)
ax.set_title('18. Área STEM: Curvas de Densidade de Ganho (Delta GPA) por Ano', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Delta GPA')
ax.set_ylabel('Densidade (KDE)')
ax.legend(title='Ano de Estudo', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)

plt.savefig(os.path.join(IMG_DIR, '18_stem_densidade_delta_gpa_por_ano.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 18_stem_densidade_delta_gpa_por_ano.png")

# GRÁFICO 19: Risco de Burnout em STEM por Ano de Estudo (%)
fig, ax = plt.subplots(figsize=(9, 5.5))
burnout_cross = pd.crosstab(df_stem['Year_of_Study'], df_stem['Burnout_Risk_Level'], normalize='index').reindex(year_order)[['Low', 'Medium', 'High']] * 100
burnout_cross.plot(kind='bar', stacked=True, ax=ax, colormap='RdYlGn_r', edgecolor='black')
ax.set_title('19. Área STEM: Evolução do Risco de Burnout por Ano de Estudo (%)', fontsize=13, weight='bold', pad=15)
ax.set_ylabel('Proporção de Estudantes (%)')
ax.set_xlabel('Ano de Estudo')
ax.tick_params(axis='x', rotation=20)
ax.legend(title='Risco de Burnout', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)

plt.savefig(os.path.join(IMG_DIR, '19_stem_burnout_por_ano.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 19_stem_burnout_por_ano.png")

# GRÁFICO 20: Retenção de Habilidades vs Carga de IA em STEM por Ano
fig, ax = plt.subplots(figsize=(9.5, 5.5))
stem_ret_hours = pd.DataFrame({
    'Ano': year_order,
    'Horas de GenAI / Sem': [df_stem[df_stem['Year_of_Study']==y]['Weekly_GenAI_Hours'].mean() for y in year_order],
    'Score Retenção': [df_stem[df_stem['Year_of_Study']==y]['Skill_Retention_Score'].mean() for y in year_order]
})
ax2 = ax.twinx()
line1 = ax.plot(stem_ret_hours['Ano'], stem_ret_hours['Horas de GenAI / Sem'], color='#1f77b4', marker='s', linewidth=2.5, label='Horas GenAI / Sem (Eixo Esq.)')
line2 = ax2.plot(stem_ret_hours['Ano'], stem_ret_hours['Score Retenção'], color='#2ca02c', marker='^', linewidth=2.5, linestyle='--', label='Retenção Cognitiva (Eixo Dir.)')
ax.set_title('20. Área STEM: Uso de IA vs Retenção de Habilidades por Ano', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Ano de Estudo')
ax.set_ylabel('Média de Horas Semanais de GenAI', color='#1f77b4')
ax2.set_ylabel('Score Médio de Retenção (0-100)', color='#2ca02c')

lines = line1 + line2
labels = [l.get_label() for l in lines]
ax.legend(lines, labels, title='Métricas STEM', bbox_to_anchor=(1.12, 1), loc='upper left', frameon=True)

plt.savefig(os.path.join(IMG_DIR, '20_stem_horas_ia_vs_retencao_por_ano.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 20_stem_horas_ia_vs_retencao_por_ano.png")

print("Pipeline de análise estatística de STEM por ano finalizado com sucesso.")
