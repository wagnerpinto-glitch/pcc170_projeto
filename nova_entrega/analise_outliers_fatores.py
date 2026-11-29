"""
Script: Análise Aprofundada de Outliers (Detecção, Perfil e Impacto no Experimento Fatorial)
Subpopulação: Alunos STEM Junior (N = 3.279)
Destino: /home/wagner/pcc170/nova_entrega

GUARDRAILS VISUAIS:
1. Gráficos 100% individuais (1 figura isolada por arquivo).
2. Legendas sempre posicionadas FORA da área dos gráficos (bbox_to_anchor externo).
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

df = pd.read_csv(CSV_PATH)
df['GPA_Delta'] = df['Post_Semester_GPA'] - df['Pre_Semester_GPA']

sub = df[(df['Major_Category'] == 'STEM') & (df['Year_of_Study'] == 'Junior')].copy()
N = len(sub)

factors_dict = {
    'GPA_Delta': 'Delta GPA (Y - Resposta)',
    'Traditional_Study_Hours': 'Estudo Tradicional (Fator A)',
    'Weekly_GenAI_Hours': 'Uso de GenAI (Fator B)',
    'Anxiety_Level_During_Exams': 'Nível de Ansiedade (Fator C)'
}

# 1. Detecção Sistemática de Outliers (Tukey IQR e Z-score)
outliers_summary = {}
masks_outliers = {}

for col, name in factors_dict.items():
    s = sub[col]
    q1 = float(s.quantile(0.25))
    q3 = float(s.quantile(0.75))
    iqr = float(q3 - q1)
    
    lower_tukey = float(q1 - 1.5 * iqr)
    upper_tukey = float(q3 + 1.5 * iqr)
    extreme_lower = float(q1 - 3.0 * iqr)
    extreme_upper = float(q3 + 3.0 * iqr)
    
    mask_tukey = (s < lower_tukey) | (s > upper_tukey)
    mask_extreme = (s < extreme_lower) | (s > extreme_upper)
    
    z_scores = np.abs(stats.zscore(s))
    mask_z = z_scores > 3.0
    
    masks_outliers[col] = mask_tukey
    
    outliers_summary[col] = {
        'factor_name': name,
        'q1': round(q1, 4),
        'q3': round(q3, 4),
        'iqr': round(iqr, 4),
        'tukey_lower_bound': round(lower_tukey, 4),
        'tukey_upper_bound': round(upper_tukey, 4),
        'n_outliers_tukey': int(mask_tukey.sum()),
        'percent_outliers_tukey': round(float(mask_tukey.sum() / N * 100), 2),
        'outliers_below_lower': int((s < lower_tukey).sum()),
        'outliers_above_upper': int((s > upper_tukey).sum()),
        'n_outliers_extreme_3iqr': int(mask_extreme.sum()),
        'n_outliers_zscore_3': int(mask_z.sum()),
        'min_outlier_val': round(float(s[mask_tukey].min()), 4) if mask_tukey.sum() > 0 else None,
        'max_outlier_val': round(float(s[mask_tukey].max()), 4) if mask_tukey.sum() > 0 else None
    }

# 2. Avaliação de Impacto e Sensibilidade (Com vs Sem Outliers)
mask_any_outlier = masks_outliers['GPA_Delta'] | masks_outliers['Traditional_Study_Hours'] | masks_outliers['Weekly_GenAI_Hours']
sub_clean = sub[~mask_any_outlier].copy()
N_clean = len(sub_clean)

# Comparação de Correlações
corr_impact = {}
for col in ['Traditional_Study_Hours', 'Weekly_GenAI_Hours', 'Anxiety_Level_During_Exams']:
    r_orig, p_orig = stats.pearsonr(sub[col], sub['GPA_Delta'])
    r_clean, p_clean = stats.pearsonr(sub_clean[col], sub_clean['GPA_Delta'])
    corr_impact[col] = {
        'factor': factors_dict[col],
        'r_original': round(float(r_orig), 4),
        'p_original': float(p_orig),
        'r_without_outliers': round(float(r_clean), 4),
        'p_without_outliers': float(p_clean),
        'delta_r': round(float(r_clean - r_orig), 4)
    }

# Comparação dos 8 Tratamentos do Fatorial 2^3
med_A = float(sub['Traditional_Study_Hours'].median())
med_B = float(sub['Weekly_GenAI_Hours'].median())
med_C = float(sub['Anxiety_Level_During_Exams'].median())

sub['A'] = np.where(sub['Traditional_Study_Hours'] >= med_A, '+', '-')
sub['B'] = np.where(sub['Weekly_GenAI_Hours'] >= med_B, '+', '-')
sub['C'] = np.where(sub['Anxiety_Level_During_Exams'] >= med_C, '+', '-')
sub['Trt'] = 'A(' + sub['A'] + ') B(' + sub['B'] + ') C(' + sub['C'] + ')'

sub_clean['A'] = np.where(sub_clean['Traditional_Study_Hours'] >= med_A, '+', '-')
sub_clean['B'] = np.where(sub_clean['Weekly_GenAI_Hours'] >= med_B, '+', '-')
sub_clean['C'] = np.where(sub_clean['Anxiety_Level_During_Exams'] >= med_C, '+', '-')
sub_clean['Trt'] = 'A(' + sub_clean['A'] + ') B(' + sub_clean['B'] + ') C(' + sub_clean['C'] + ')'

treat_comp = {}
for t in sorted(sub['Trt'].unique()):
    s_orig = sub[sub['Trt'] == t]['GPA_Delta']
    s_cln = sub_clean[sub_clean['Trt'] == t]['GPA_Delta']
    treat_comp[t] = {
        'n_orig': int(len(s_orig)),
        'mean_orig': round(float(s_orig.mean()), 4),
        'var_orig': round(float(s_orig.var()), 4),
        'n_clean': int(len(s_cln)),
        'mean_clean': round(float(s_cln.mean()), 4),
        'var_clean': round(float(s_cln.var()), 4),
        'mean_difference': round(float(s_cln.mean() - s_orig.mean()), 4)
    }

# Perfil dos Outliers de GenAI (> 32.2h)
out_ai = sub[sub['Weekly_GenAI_Hours'] > outliers_summary['Weekly_GenAI_Hours']['tukey_upper_bound']]
non_out_ai = sub[sub['Weekly_GenAI_Hours'] <= outliers_summary['Weekly_GenAI_Hours']['tukey_upper_bound']]

ai_outlier_profile = {
    'count': int(len(out_ai)),
    'burnout_high_risk_percent': round(float((out_ai['Burnout_Risk_Level'] == 'High').mean() * 100), 2),
    'burnout_high_risk_percent_baseline': round(float((non_out_ai['Burnout_Risk_Level'] == 'High').mean() * 100), 2),
    'mean_anxiety': round(float(out_ai['Anxiety_Level_During_Exams'].mean()), 2),
    'mean_anxiety_baseline': round(float(non_out_ai['Anxiety_Level_During_Exams'].mean()), 2),
    'mean_dependency': round(float(out_ai['Perceived_AI_Dependency'].mean()), 2),
    'mean_dependency_baseline': round(float(non_out_ai['Perceived_AI_Dependency'].mean()), 2),
    'mean_study_hours': round(float(out_ai['Traditional_Study_Hours'].mean()), 2),
    'mean_study_hours_baseline': round(float(non_out_ai['Traditional_Study_Hours'].mean()), 2)
}

outliers_export = {
    'population_size': N,
    'clean_population_size': N_clean,
    'outliers_summary_by_variable': outliers_summary,
    'correlation_impact_comparison': corr_impact,
    'factorial_treatments_impact_comparison': treat_comp,
    'genai_outliers_behavioral_profile': ai_outlier_profile
}

with open(os.path.join(OUTPUT_DIR, 'analise_outliers_fatores_stem_junior.json'), 'w', encoding='utf-8') as f:
    json.dump(outliers_export, f, indent=2, ensure_ascii=False)

# Exportar CSV de comparação dos tratamentos
df_treat_comp = pd.DataFrame(treat_comp).T
df_treat_comp.index.name = 'Tratamento_2k'
df_treat_comp.to_csv(os.path.join(OUTPUT_DIR, 'tabela_impacto_outliers_tratamentos_2k.csv'))

print("Dados analíticos de outliers exportados com sucesso.")

# ==============================================================================
# GERAÇÃO DE NOVOS GRÁFICOS INDIVIDUAIS DE OUTLIERS COM GUARDRAILS:
# Gráfico 42: Boxplot com Limites de Tukey de Delta GPA (Y)
# Gráfico 43: Boxplot com Limites de Tukey de Horas GenAI (Fator B)
# Gráfico 44: Boxplot com Limites de Tukey de Estudo Tradicional (Fator A)
# Gráfico 45: Perfil Comparativo dos Outliers de GenAI (>32.2h) vs População Regular
# Gráfico 46: Impacto da Remoção de Outliers nas Médias dos 8 Tratamentos Fatoriais
# ==============================================================================
print("Iniciando geração dos gráficos individuais de outliers...")

# GRÁFICO 42: Boxplot com Limites de Tukey de Delta GPA (Y)
fig, ax = plt.subplots(figsize=(9.5, 5.5))
sns.boxplot(x=sub['GPA_Delta'], color='#a1d99b', ax=ax, flierprops={'marker':'o', 'markerfacecolor':'red', 'markersize':6, 'alpha':0.6})
ax.axvline(outliers_summary['GPA_Delta']['tukey_lower_bound'], color='#cb181d', linestyle='--', linewidth=1.5,
           label=f'Limite Inferior Tukey ({outliers_summary["GPA_Delta"]["tukey_lower_bound"]:.3f})')
ax.axvline(outliers_summary['GPA_Delta']['tukey_upper_bound'], color='#cb181d', linestyle='--', linewidth=1.5,
           label=f'Limite Superior Tukey ({outliers_summary["GPA_Delta"]["tukey_upper_bound"]:.3f})')
ax.axvline(0, color='gray', linestyle=':', linewidth=1.2, label='Delta = 0')

ax.set_title('42. Diagnóstico de Outliers de Tukey: Delta GPA (Variável de Resposta Y)', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Delta GPA (Pós - Pré)')

outlier_point = mlines.Line2D([], [], color='red', marker='o', linestyle='None', markersize=6,
                              label=f'Outliers Detectados: {outliers_summary["GPA_Delta"]["n_outliers_tukey"]} ({outliers_summary["GPA_Delta"]["percent_outliers_tukey"]}%)')
handles, labels = ax.get_legend_handles_labels()
handles.append(outlier_point)
ax.legend(handles=handles, title='Limites e Outliers', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)

plt.savefig(os.path.join(IMG_DIR, '42_outliers_tukey_delta_gpa.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 42_outliers_tukey_delta_gpa.png")

# GRÁFICO 43: Boxplot com Limites de Tukey de Horas GenAI (Fator B)
fig, ax = plt.subplots(figsize=(9.5, 5.5))
sns.boxplot(x=sub['Weekly_GenAI_Hours'], color='#fdae6b', ax=ax, flierprops={'marker':'o', 'markerfacecolor':'red', 'markersize':6, 'alpha':0.6})
ax.axvline(outliers_summary['Weekly_GenAI_Hours']['tukey_upper_bound'], color='#cb181d', linestyle='--', linewidth=1.5,
           label=f'Limite Superior Tukey ({outliers_summary["Weekly_GenAI_Hours"]["tukey_upper_bound"]:.2f} h)')
ax.axvline(outliers_summary['Weekly_GenAI_Hours']['q3'], color='#3182bd', linestyle=':', linewidth=1.5,
           label=f'Terceiro Quartil Q3 ({outliers_summary["Weekly_GenAI_Hours"]["q3"]:.2f} h)')

ax.set_title('43. Diagnóstico de Outliers de Tukey: Uso Semanal de GenAI (Fator B)', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Horas Semanais de GenAI')

outlier_point_b = mlines.Line2D([], [], color='red', marker='o', linestyle='None', markersize=6,
                                label=f'Outliers de Uso Extremo: {outliers_summary["Weekly_GenAI_Hours"]["n_outliers_tukey"]} ({outliers_summary["Weekly_GenAI_Hours"]["percent_outliers_tukey"]}%)')
handles_b, labels_b = ax.get_legend_handles_labels()
handles_b.append(outlier_point_b)
ax.legend(handles=handles_b, title='Limites e Outliers', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)

plt.savefig(os.path.join(IMG_DIR, '43_outliers_tukey_genai_horas.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 43_outliers_tukey_genai_horas.png")

# GRÁFICO 44: Boxplot com Limites de Tukey de Estudo Tradicional (Fator A)
fig, ax = plt.subplots(figsize=(9.5, 5.5))
sns.boxplot(x=sub['Traditional_Study_Hours'], color='#9ecae1', ax=ax, flierprops={'marker':'o', 'markerfacecolor':'red', 'markersize':6, 'alpha':0.6})
ax.axvline(outliers_summary['Traditional_Study_Hours']['tukey_upper_bound'], color='#cb181d', linestyle='--', linewidth=1.5,
           label=f'Limite Superior Tukey ({outliers_summary["Traditional_Study_Hours"]["tukey_upper_bound"]:.2f} h)')

ax.set_title('44. Diagnóstico de Outliers de Tukey: Estudo Tradicional (Fator A)', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Horas Semanais de Estudo Tradicional')

outlier_point_a = mlines.Line2D([], [], color='red', marker='o', linestyle='None', markersize=6,
                                label=f'Outliers Detectados: {outliers_summary["Traditional_Study_Hours"]["n_outliers_tukey"]} ({outliers_summary["Traditional_Study_Hours"]["percent_outliers_tukey"]}%)')
handles_a, labels_a = ax.get_legend_handles_labels()
handles_a.append(outlier_point_a)
ax.legend(handles=handles_a, title='Limites e Outliers', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)

plt.savefig(os.path.join(IMG_DIR, '44_outliers_tukey_estudo_tradicional.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 44_outliers_tukey_estudo_tradicional.png")

# GRÁFICO 45: Perfil Comparativo: Outliers de GenAI (>32.2h) vs População Regular
fig, ax = plt.subplots(figsize=(10, 5.5))
df_profile = pd.DataFrame({
    'Indicador': ['Risco Alto Burnout (%)', 'Dependência Percebida (1-10)', 'Ansiedade em Provas (1-10)', 'Estudo Tradicional (h)'],
    'Outliers de IA (>32.2h)': [ai_outlier_profile['burnout_high_risk_percent'], ai_outlier_profile['mean_dependency'], ai_outlier_profile['mean_anxiety'], ai_outlier_profile['mean_study_hours']],
    'Demais Estudantes': [ai_outlier_profile['burnout_high_risk_percent_baseline'], ai_outlier_profile['mean_dependency_baseline'], ai_outlier_profile['mean_anxiety_baseline'], ai_outlier_profile['mean_study_hours_baseline']]
})
df_profile_melted = df_profile.melt(id_vars='Indicador', var_name='Grupo de Estudantes', value_name='Valor')

sns.barplot(data=df_profile_melted, x='Indicador', y='Valor', hue='Grupo de Estudantes', palette=['#de2d26', '#3182bd'], ax=ax, edgecolor='black')
ax.set_title('45. Perfil Comportamental e Emocional: Outliers de GenAI vs Demais Alunos', fontsize=13, weight='bold', pad=15)
ax.set_ylabel('Valor Médio / Percentual')
ax.tick_params(axis='x', rotation=15)
ax.legend(title='Grupo de Estudantes', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)

plt.savefig(os.path.join(IMG_DIR, '45_perfil_outliers_genai_vs_populacao.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 45_perfil_outliers_genai_vs_populacao.png")

# GRÁFICO 46: Impacto da Remoção de Outliers nas Médias dos 8 Tratamentos Fatoriais
fig, ax = plt.subplots(figsize=(10.5, 5.5))
trts_ordered = sorted(treat_comp.keys())
df_treat_plot = pd.DataFrame({
    'Tratamento': trts_ordered,
    'Média Amostral Original': [treat_comp[t]['mean_orig'] for t in trts_ordered],
    'Média Sem Outliers': [treat_comp[t]['mean_clean'] for t in trts_ordered]
})
df_treat_melted = df_treat_plot.melt(id_vars='Tratamento', var_name='Cenário de Dados', value_name='Delta_GPA_Medio')

sns.barplot(data=df_treat_melted, x='Tratamento', y='Delta_GPA_Medio', hue='Cenário de Dados', palette=['#756bb1', '#bcbddc'], ax=ax, edgecolor='black')
ax.set_title('46. Teste de Sensibilidade Fatorial: Médias com vs sem Outliers nos 8 Tratamentos', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Tratamento Fatorial: A(Estudo) B(GenAI) C(Ansiedade)')
ax.set_ylabel('Delta GPA Médio')
ax.tick_params(axis='x', rotation=25)
ax.legend(title='Cenário Experimental', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)

plt.savefig(os.path.join(IMG_DIR, '46_impacto_outliers_medias_fatoriais_2k.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 46_impacto_outliers_medias_fatoriais_2k.png")

print("Todos os 5 novos gráficos de outliers foram gerados individualmente com sucesso e guardrails respeitados.")
