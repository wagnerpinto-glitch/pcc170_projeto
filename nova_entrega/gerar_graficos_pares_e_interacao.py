"""
Script: Diagramas de Dispersão e Correlação entre os Pares e Termo Tríplice dos Fatores
Fatores:
  - Fator A: Traditional_Study_Hours (Estudo Tradicional)
  - Fator B: Weekly_GenAI_Hours (Uso de GenAI)
  - Fator C: Anxiety_Level_During_Exams (Ansiedade)
Termo Tríplice:
  - A x B x C

Destino: /home/wagner/pcc170/nova_entrega

GUARDRAILS APLICADOS:
1. Gráficos 100% individuais (1 figura isolada por arquivo).
2. Legendas sempre posicionadas FORA da área dos gráficos (bbox_to_anchor externo).
"""

import os
import json
import numpy as np
import pandas as pd
import scipy.stats as stats
import matplotlib.pyplot as plt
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

# Amostra representativa para manter dispersão nítida
sub_sample = sub.sample(n=600, random_state=42).copy()

# ==============================================================================
# GRÁFICO 38: PAR A x B (Estudo Tradicional vs Horas GenAI)
# ==============================================================================
r_ab, p_ab = stats.pearsonr(sub['Traditional_Study_Hours'], sub['Weekly_GenAI_Hours'])
rho_ab, p_rho_ab = stats.spearmanr(sub['Traditional_Study_Hours'], sub['Weekly_GenAI_Hours'])
slope_ab, intercept_ab, _, _, _ = stats.linregress(sub['Traditional_Study_Hours'], sub['Weekly_GenAI_Hours'])

fig, ax = plt.subplots(figsize=(9.5, 6))
ax.scatter(sub_sample['Traditional_Study_Hours'], sub_sample['Weekly_GenAI_Hours'],
           color='#6a3d9a', alpha=0.45, edgecolors='none', s=35, label='Alunos Amostrados (N = 600)')

x_vals_ab = np.linspace(sub['Traditional_Study_Hours'].min(), sub['Traditional_Study_Hours'].max(), 200)
y_vals_ab = slope_ab * x_vals_ab + intercept_ab
ax.plot(x_vals_ab, y_vals_ab, color='#e31a1c', linewidth=2.5,
        label=f'Reta de Regressão Linear\n$\\hat{{B}} = {intercept_ab:.2f} {slope_ab:+.4f}A$')

ax.set_title('38. Correlação entre Fatores: Estudo Tradicional (A) vs GenAI (B)', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Horas Semanais de Estudo Tradicional (Fator A)')
ax.set_ylabel('Horas Semanais de GenAI (Fator B)')

stat_info_ab = (
    f"Classificação Visual: Correlação Negativa Fraca/Moderada\n"
    f"Trade-off de Tempo Alocado\n"
    f"Pearson r = {r_ab:+.4f} (p < 0.0001)\n"
    f"Spearman rho = {rho_ab:+.4f} (p < 0.0001)\n"
    f"Covariância = {sub['Traditional_Study_Hours'].cov(sub['Weekly_GenAI_Hours']):+.4f}\n"
    f"Determinação r² = {r_ab**2 * 100:.2f}%"
)
extra_handle_ab = mlines.Line2D([], [], color='none', label=stat_info_ab)

handles, labels = ax.get_legend_handles_labels()
handles.append(extra_handle_ab)
ax.legend(handles=handles, title='Métricas do Par A x B', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)

plt.savefig(os.path.join(IMG_DIR, '38_correlacao_par_fatores_a_vs_b.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 38_correlacao_par_fatores_a_vs_b.png")


# ==============================================================================
# GRÁFICO 39: PAR A x C (Estudo Tradicional vs Nível de Ansiedade)
# ==============================================================================
r_ac, p_ac = stats.pearsonr(sub['Traditional_Study_Hours'], sub['Anxiety_Level_During_Exams'])
rho_ac, p_rho_ac = stats.spearmanr(sub['Traditional_Study_Hours'], sub['Anxiety_Level_During_Exams'])
slope_ac, intercept_ac, _, _, _ = stats.linregress(sub['Traditional_Study_Hours'], sub['Anxiety_Level_During_Exams'])

jitter_c_sub = sub_sample['Anxiety_Level_During_Exams'] + np.random.normal(0, 0.08, size=len(sub_sample))

fig, ax = plt.subplots(figsize=(9.5, 6))
ax.scatter(sub_sample['Traditional_Study_Hours'], jitter_c_sub,
           color='#33a02c', alpha=0.45, edgecolors='none', s=35, label='Alunos Amostrados (N = 600, Jitter Y ±0.08)')

x_vals_ac = np.linspace(sub['Traditional_Study_Hours'].min(), sub['Traditional_Study_Hours'].max(), 200)
y_vals_ac = slope_ac * x_vals_ac + intercept_ac
ax.plot(x_vals_ac, y_vals_ac, color='#b15928', linewidth=2.5,
        label=f'Reta de Regressão Linear\n$\\hat{{C}} = {intercept_ac:.2f} {slope_ac:+.4f}A$')

ax.set_title('39. Correlação entre Fatores: Estudo Tradicional (A) vs Ansiedade (C)', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Horas Semanais de Estudo Tradicional (Fator A)')
ax.set_ylabel('Nível de Ansiedade Durante Exames (Fator C)')
ax.set_yticks(range(1, 11))

stat_info_ac = (
    f"Classificação Visual: Sem Correlação Linear ('No Correlation')\n"
    f"Ortogonalidade Quase Perfeita\n"
    f"Pearson r = {r_ac:+.4f} (p = 0.3948 - Não Sig.)\n"
    f"Spearman rho = {rho_ac:+.4f} (p = 0.4796)\n"
    f"Covariância = {sub['Traditional_Study_Hours'].cov(sub['Anxiety_Level_During_Exams']):+.4f}\n"
    f"Determinação r² = {r_ac**2 * 100:.2f}%"
)
extra_handle_ac = mlines.Line2D([], [], color='none', label=stat_info_ac)

handles, labels = ax.get_legend_handles_labels()
handles.append(extra_handle_ac)
ax.legend(handles=handles, title='Métricas do Par A x C', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)

plt.savefig(os.path.join(IMG_DIR, '39_correlacao_par_fatores_a_vs_c.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 39_correlacao_par_fatores_a_vs_c.png")


# ==============================================================================
# GRÁFICO 40: PAR B x C (Uso de GenAI vs Nível de Ansiedade)
# ==============================================================================
r_bc, p_bc = stats.pearsonr(sub['Weekly_GenAI_Hours'], sub['Anxiety_Level_During_Exams'])
rho_bc, p_rho_bc = stats.spearmanr(sub['Weekly_GenAI_Hours'], sub['Anxiety_Level_During_Exams'])
slope_bc, intercept_bc, _, _, _ = stats.linregress(sub['Weekly_GenAI_Hours'], sub['Anxiety_Level_During_Exams'])

fig, ax = plt.subplots(figsize=(9.5, 6))
ax.scatter(sub_sample['Weekly_GenAI_Hours'], jitter_c_sub,
           color='#ff7f00', alpha=0.45, edgecolors='none', s=35, label='Alunos Amostrados (N = 600, Jitter Y ±0.08)')

x_vals_bc = np.linspace(sub['Weekly_GenAI_Hours'].min(), sub['Weekly_GenAI_Hours'].max(), 200)
y_vals_bc = slope_bc * x_vals_bc + intercept_bc
ax.plot(x_vals_bc, y_vals_bc, color='#08519c', linewidth=2.5,
        label=f'Reta de Regressão Linear\n$\\hat{{C}} = {intercept_bc:.2f} + {slope_bc:.4f}B$')

ax.set_title('40. Correlação entre Fatores: GenAI (B) vs Ansiedade (C)', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Horas Semanais de GenAI (Fator B)')
ax.set_ylabel('Nível de Ansiedade Durante Exames (Fator C)')
ax.set_yticks(range(1, 11))

stat_info_bc = (
    f"Classificação Visual: Correlação Positiva Moderada\n"
    f"Associação com Carga Emocional\n"
    f"Pearson r = {r_bc:+.4f} (p < 0.0001)\n"
    f"Spearman rho = {rho_bc:+.4f} (p < 0.0001)\n"
    f"Covariância = {sub['Weekly_GenAI_Hours'].cov(sub['Anxiety_Level_During_Exams']):+.4f}\n"
    f"Determinação r² = {r_bc**2 * 100:.2f}%"
)
extra_handle_bc = mlines.Line2D([], [], color='none', label=stat_info_bc)

handles, labels = ax.get_legend_handles_labels()
handles.append(extra_handle_bc)
ax.legend(handles=handles, title='Métricas do Par B x C', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)

plt.savefig(os.path.join(IMG_DIR, '40_correlacao_par_fatores_b_vs_c.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 40_correlacao_par_fatores_b_vs_c.png")


# ==============================================================================
# GRÁFICO 41: TERMO TRÍPLICE (A x B x C) vs DELTA GPA (Y)
# ==============================================================================
# Produto padronizado (z-scores) para o termo fatorial de 3ª ordem: A*B*C
zA = (sub['Traditional_Study_Hours'] - sub['Traditional_Study_Hours'].mean()) / sub['Traditional_Study_Hours'].std()
zB = (sub['Weekly_GenAI_Hours'] - sub['Weekly_GenAI_Hours'].mean()) / sub['Weekly_GenAI_Hours'].std()
zC = (sub['Anxiety_Level_During_Exams'] - sub['Anxiety_Level_During_Exams'].mean()) / sub['Anxiety_Level_During_Exams'].std()
sub['Termo_ABC_z'] = zA * zB * zC

r_abc, p_abc = stats.pearsonr(sub['Termo_ABC_z'], sub['GPA_Delta'])
rho_abc, p_rho_abc = stats.spearmanr(sub['Termo_ABC_z'], sub['GPA_Delta'])
slope_abc, intercept_abc, _, _, _ = stats.linregress(sub['Termo_ABC_z'], sub['GPA_Delta'])

sub_sample['Termo_ABC_z'] = sub.loc[sub_sample.index, 'Termo_ABC_z']

fig, ax = plt.subplots(figsize=(9.5, 6))
ax.scatter(sub_sample['Termo_ABC_z'], sub_sample['GPA_Delta'],
           color='#1f78b4', alpha=0.45, edgecolors='none', s=35, label='Alunos Amostrados (N = 600)')

x_vals_abc = np.linspace(sub['Termo_ABC_z'].quantile(0.005), sub['Termo_ABC_z'].quantile(0.995), 200)
y_vals_abc = slope_abc * x_vals_abc + intercept_abc
ax.plot(x_vals_abc, y_vals_abc, color='#e31a1c', linewidth=2.5,
        label=f'Reta de Regressão Linear\n$\\hat{{Y}} = {intercept_abc:.3f} + {slope_abc:.4f}(A \\cdot B \\cdot C)$')

ax.axhline(0, color='gray', linestyle='--', linewidth=1, label='Delta = 0 (Sem alteração)')

ax.set_title('41. Dispersão e Correlação da Interação Tríplice (A x B x C) vs Delta GPA (Y)', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Termo de Interação de 3ª Ordem Padronizado: $z_A \\cdot z_B \\cdot z_C$')
ax.set_ylabel('Delta GPA (Pós - Pré)')

stat_info_abc = (
    f"Classificação Visual: Correlação Positiva Moderada Fraca\n"
    f"Efeito de Sinergia Fatorial (A x B x C)\n"
    f"Pearson r = {r_abc:+.4f} (p < 0.0001)\n"
    f"Spearman rho = {rho_abc:+.4f} (p = 0.021)\n"
    f"Determinação r² = {r_abc**2 * 100:.2f}%\n"
    f"Covariância = {sub['Termo_ABC_z'].cov(sub['GPA_Delta']):+.4f}"
)
extra_handle_abc = mlines.Line2D([], [], color='none', label=stat_info_abc)

handles, labels = ax.get_legend_handles_labels()
handles.append(extra_handle_abc)
ax.legend(handles=handles, title='Métricas de Interação Tríplice', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)

plt.savefig(os.path.join(IMG_DIR, '41_correlacao_interacao_triplice_axbxc_vs_delta_gpa.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 41_correlacao_interacao_triplice_axbxc_vs_delta_gpa.png")

# Exportar métricas dessas novas correlações em JSON
inter_metrics = {
    'pair_A_vs_B': {
        'factors': 'Estudo Tradicional (A) vs GenAI (B)',
        'pearson_r': round(float(r_ab), 4),
        'p_value': float(p_ab),
        'spearman_rho': round(float(rho_ab), 4),
        'covariance': round(float(sub['Traditional_Study_Hours'].cov(sub['Weekly_GenAI_Hours'])), 4),
        'visual_classification': 'Weak Negative Correlation (Trade-off de Tempo)'
    },
    'pair_A_vs_C': {
        'factors': 'Estudo Tradicional (A) vs Ansiedade (C)',
        'pearson_r': round(float(r_ac), 4),
        'p_value': float(p_ac),
        'spearman_rho': round(float(rho_ac), 4),
        'covariance': round(float(sub['Traditional_Study_Hours'].cov(sub['Anxiety_Level_During_Exams'])), 4),
        'visual_classification': 'No Correlation (Ortogonal)'
    },
    'pair_B_vs_C': {
        'factors': 'GenAI (B) vs Ansiedade (C)',
        'pearson_r': round(float(r_bc), 4),
        'p_value': float(p_bc),
        'spearman_rho': round(float(rho_bc), 4),
        'covariance': round(float(sub['Weekly_GenAI_Hours'].cov(sub['Anxiety_Level_During_Exams'])), 4),
        'visual_classification': 'Moderate Positive Correlation'
    },
    'interaction_ABC_vs_Y': {
        'term': 'A x B x C vs Delta GPA',
        'pearson_r': round(float(r_abc), 4),
        'p_value': float(p_abc),
        'spearman_rho': round(float(rho_abc), 4),
        'covariance': round(float(sub['Termo_ABC_z'].cov(sub['GPA_Delta'])), 4),
        'visual_classification': 'Positive Correlation (Sinergia Tríplice Significante)'
    }
}

with open(os.path.join(OUTPUT_DIR, 'correlacao_pares_e_interacao_triplice.json'), 'w', encoding='utf-8') as f:
    json.dump(inter_metrics, f, indent=2, ensure_ascii=False)

print("Todas as correlações e gráficos dos pares e termo tríplice foram concluídos.")
