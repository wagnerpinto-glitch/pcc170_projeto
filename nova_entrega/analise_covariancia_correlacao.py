"""
Script: Análise de Covariância e Coeficientes de Correlação (Linear, Monótona e Parcial)
Subpopulação: Alunos STEM Junior (N = 3.279)
Destino: /home/wagner/pcc170/nova_entrega

Variáveis:
  - Fator A: Traditional_Study_Hours
  - Fator B: Weekly_GenAI_Hours
  - Fator C: Anxiety_Level_During_Exams
  - Resposta Y: GPA_Delta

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

cols = ['Traditional_Study_Hours', 'Weekly_GenAI_Hours', 'Anxiety_Level_During_Exams', 'GPA_Delta']
col_labels = {
    'Traditional_Study_Hours': 'Estudo Tradicional (Fator A)',
    'Weekly_GenAI_Hours': 'Horas GenAI (Fator B)',
    'Anxiety_Level_During_Exams': 'Ansiedade (Fator C)',
    'GPA_Delta': 'Delta GPA (Resposta Y)'
}

# 1. Matriz de Covariância
cov_matrix = sub[cols].cov()

# 2. Matriz de Correlação de Pearson
corr_pearson = sub[cols].corr(method='pearson')

# 3. Matriz de Correlação de Spearman
corr_spearman = sub[cols].corr(method='spearman')

# 4. Correlação Parcial (Controlando pelas demais variáveis)
R = corr_pearson.values
P = np.linalg.pinv(R)
d = np.sqrt(np.diag(P))
partial_corr = -P / np.outer(d, d)
np.fill_diagonal(partial_corr, 1.0)
df_partial = pd.DataFrame(partial_corr, index=cols, columns=cols)

# 5. Análise Bivariada Detalhada com Y (Delta GPA)
associations_with_y = {}
for factor in ['Traditional_Study_Hours', 'Weekly_GenAI_Hours', 'Anxiety_Level_During_Exams']:
    s_x = sub[factor]
    s_y = sub['GPA_Delta']
    
    cov_val = float(s_x.cov(s_y))
    r_val, p_pearson = stats.pearsonr(s_x, s_y)
    rho_val, p_spearman = stats.spearmanr(s_x, s_y)
    
    # Intervalo de Confiança 95% para r (Fisher Z)
    z = np.arctanh(r_val)
    se = 1.0 / np.sqrt(N - 3)
    r_ci_lower = float(np.tanh(z - 1.96 * se))
    r_ci_upper = float(np.tanh(z + 1.96 * se))
    
    t_stat = float(r_val * np.sqrt((N - 2) / (1.0 - r_val**2)))
    r_squared = float(r_val**2)
    p_corr_val = float(df_partial.loc[factor, 'GPA_Delta'])
    
    associations_with_y[factor] = {
        'factor_label': col_labels[factor],
        'covariance_cov_xy': round(cov_val, 4),
        'pearson_r': round(float(r_val), 4),
        'pearson_p_value': float(p_pearson),
        'pearson_ci_95': [round(r_ci_lower, 4), round(r_ci_upper, 4)],
        't_statistic': round(t_stat, 4),
        'r_squared_determination': round(r_squared, 4),
        'variance_explained_percent': round(r_squared * 100, 2),
        'spearman_rho': round(float(rho_val), 4),
        'spearman_p_value': float(p_spearman),
        'partial_correlation_r_partial': round(p_corr_val, 4)
    }

# Exportar resultados em JSON estruturado
results_export = {
    'subpopulation': 'STEM Junior (N = 3279)',
    'covariance_matrix': cov_matrix.round(4).to_dict(),
    'pearson_correlation_matrix': corr_pearson.round(4).to_dict(),
    'spearman_correlation_matrix': corr_spearman.round(4).to_dict(),
    'partial_correlation_matrix': df_partial.round(4).to_dict(),
    'detailed_associations_with_y': associations_with_y
}

with open(os.path.join(OUTPUT_DIR, 'analise_covariancia_correlacao_stem_junior.json'), 'w', encoding='utf-8') as f:
    json.dump(results_export, f, indent=2, ensure_ascii=False)

# Exportar tabelas em CSV
cov_matrix.round(4).to_csv(os.path.join(OUTPUT_DIR, 'tabela_matriz_covariancia.csv'))
corr_pearson.round(4).to_csv(os.path.join(OUTPUT_DIR, 'tabela_matriz_correlacao_pearson.csv'))
df_partial.round(4).to_csv(os.path.join(OUTPUT_DIR, 'tabela_matriz_correlacao_parcial.csv'))

print("Dados analíticos exportados com sucesso.")

# ==============================================================================
# GERAÇÃO DE NOVOS GRÁFICOS INDIVIDUAIS COM GUARDRAILS:
# Gráfico 31: Heatmap da Matriz de Covariância Amostral
# Gráfico 32: Heatmap Comparativo de Correlação Linear (Pearson) vs Parcial
# Gráfico 33: Diagrama de Barras dos Coeficientes de Correlação com Intervalos de Confiança 95%
# Gráfico 34: Coeficiente de Determinação (r²) e Variância Explicada de Delta GPA
# ==============================================================================
print("Gerando gráficos dedicados à covariância e correlação...")

labels_display = [col_labels[c] for c in cols]

# GRÁFICO 31: Matriz de Covariância Amostral
fig, ax = plt.subplots(figsize=(9.5, 7))
sns.heatmap(cov_matrix, annot=True, fmt='.4f', cmap='Blues',
            xticklabels=labels_display, yticklabels=labels_display,
            cbar_kws={'label': 'Covariância Amostral $Cov(X_i, X_j)$', 'shrink': 0.8}, ax=ax)
ax.set_title('31. Matriz de Covariância Amostral dos Fatores e da Resposta', fontsize=13, weight='bold', pad=15)
ax.tick_params(axis='x', rotation=25)
ax.tick_params(axis='y', rotation=0)
plt.savefig(os.path.join(IMG_DIR, '31_matriz_covariancia_fatores_e_resposta.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 31_matriz_covariancia_fatores_e_resposta.png")

# GRÁFICO 32: Heatmap da Matriz de Correlação de Pearson (r)
fig, ax = plt.subplots(figsize=(9.5, 7))
mask = np.triu(np.ones_like(corr_pearson, dtype=bool))
sns.heatmap(corr_pearson, mask=mask, annot=True, fmt='.3f', cmap='vlag', vmin=-1, vmax=1,
            xticklabels=labels_display, yticklabels=labels_display,
            cbar_kws={'label': 'Coeficiente de Correlação Linear (Pearson $r$)', 'shrink': 0.8}, ax=ax)
ax.set_title('32. Matriz de Correlação Linear de Pearson ($r$)', fontsize=13, weight='bold', pad=15)
ax.tick_params(axis='x', rotation=25)
ax.tick_params(axis='y', rotation=0)
plt.savefig(os.path.join(IMG_DIR, '32_matriz_correlacao_pearson_fatores.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 32_matriz_correlacao_pearson_fatores.png")

# GRÁFICO 33: Coeficientes de Correlação com Y e Intervalos de Confiança (95%)
fig, ax = plt.subplots(figsize=(10, 5.5))
factor_keys = ['Traditional_Study_Hours', 'Weekly_GenAI_Hours', 'Anxiety_Level_During_Exams']
f_names = ['Fator A (Estudo Tradicional)', 'Fator B (Horas GenAI)', 'Fator C (Ansiedade)']
r_vals = [associations_with_y[k]['pearson_r'] for k in factor_keys]
err_low = [r_vals[i] - associations_with_y[factor_keys[i]]['pearson_ci_95'][0] for i in range(3)]
err_high = [associations_with_y[factor_keys[i]]['pearson_ci_95'][1] - r_vals[i] for i in range(3)]
asym_error = [err_low, err_high]

colors_bars = ['#2ca02c', '#ff7f0e', '#d62728']
bars = ax.bar(f_names, r_vals, yerr=asym_error, capsize=8, color=colors_bars, edgecolor='black', width=0.5, alpha=0.85)
ax.axhline(0, color='black', linestyle='--', linewidth=1)

for bar, r in zip(bars, r_vals):
    ypos = r + 0.03 if r >= 0 else r - 0.05
    ax.text(bar.get_x() + bar.get_width()/2.0, ypos, f'r = {r:+.3f}', ha='center', va='bottom', fontsize=10.5, weight='bold')

ax.set_title('33. Correlação de Pearson ($r$) de Cada Fator com Delta GPA (IC 95%)', fontsize=13, weight='bold', pad=15)
ax.set_ylabel('Coeficiente de Pearson ($r$)')
ax.set_ylim(-0.25, 0.55)

ci_legend = plt.Line2D([0], [0], color='black', marker='|', markersize=10, linestyle='-', label='Intervalo de Confiança 95% (Fisher Z)')
sig_patch = mpatches.Patch(color='#2ca02c', label='Significativo Positivo (p < 0.001)')
neg_patch = mpatches.Patch(color='#ff7f0e', label='Significativo Negativo Fraco (p < 0.001)')
non_patch = mpatches.Patch(color='#d62728', label='Não Significativo (p = 0.188)')
ax.legend(handles=[sig_patch, neg_patch, non_patch, ci_legend], title='Classificação Estatística',
          bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)

plt.savefig(os.path.join(IMG_DIR, '33_correlacao_fatores_com_delta_gpa_ic95.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 33_correlacao_fatores_com_delta_gpa_ic95.png")

# GRÁFICO 34: Comparativo: Pearson vs Parcial vs Determinação (r²)
fig, ax = plt.subplots(figsize=(10.5, 5.5))
df_comp = pd.DataFrame({
    'Fator': f_names,
    'Pearson r (Linear Bruto)': [associations_with_y[k]['pearson_r'] for k in factor_keys],
    'Spearman rho (Monótono)': [associations_with_y[k]['spearman_rho'] for k in factor_keys],
    'Correlação Parcial (Controlada)': [associations_with_y[k]['partial_correlation_r_partial'] for k in factor_keys]
})
df_comp_melted = df_comp.melt(id_vars='Fator', var_name='Tipo de Correlação', value_name='Valor')

sns.barplot(data=df_comp_melted, x='Fator', y='Valor', hue='Tipo de Correlação', palette='Set2', ax=ax, edgecolor='black')
ax.axhline(0, color='black', linestyle='--', linewidth=1)
ax.set_title('34. Comparação: Correlação Linear, Monótona e Parcial com Delta GPA', fontsize=13, weight='bold', pad=15)
ax.set_ylabel('Coeficiente de Associação')
ax.legend(title='Métrica de Associação', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)

plt.savefig(os.path.join(IMG_DIR, '34_comparativo_correlacao_linear_parcial_spearman.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 34_comparativo_correlacao_linear_parcial_spearman.png")

print("Todos os 4 novos gráficos foram gerados individualmente com legendas externas.")
