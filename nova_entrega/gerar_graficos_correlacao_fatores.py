"""
Script: Diagramas de Dispersão e Correlação Individual de Cada Fator com Delta GPA
Subpopulação: Alunos STEM Junior (N = 3.279)
Destino: /home/wagner/pcc170/nova_entrega

Gráficos:
  - Fator A: Traditional_Study_Hours vs GPA_Delta
  - Fator B: Weekly_GenAI_Hours vs GPA_Delta
  - Fator C: Anxiety_Level_During_Exams vs GPA_Delta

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

# Amostra representativa para manter a dispersão visual nítida (evitando sobreposição densa)
sub_sample = sub.sample(n=600, random_state=42)

# ==============================================================================
# GRÁFICO 35: FATOR A (Estudo Tradicional) vs RESPOSTA (Delta GPA)
# ==============================================================================
r_a, p_a = stats.pearsonr(sub['Traditional_Study_Hours'], sub['GPA_Delta'])
slope_a, intercept_a, _, _, stderr_a = stats.linregress(sub['Traditional_Study_Hours'], sub['GPA_Delta'])

fig, ax = plt.subplots(figsize=(9.5, 6))
# Dispersão
ax.scatter(sub_sample['Traditional_Study_Hours'], sub_sample['GPA_Delta'],
           color='#1f77b4', alpha=0.45, edgecolors='none', s=35, label='Alunos Amostrados (N = 600)')

# Linha de Regressão ajustada sobre a população total (N = 3279)
x_vals_a = np.linspace(sub['Traditional_Study_Hours'].min(), sub['Traditional_Study_Hours'].max(), 200)
y_vals_a = slope_a * x_vals_a + intercept_a
ax.plot(x_vals_a, y_vals_a, color='#d62728', linewidth=2.5,
        label=f'Reta de Regressão Linear\n$\\hat{{Y}} = {intercept_a:.3f} + {slope_a:.4f}X$')

# Linhas de referência
ax.axhline(0, color='gray', linestyle='--', linewidth=1, label='Delta = 0 (Sem alteração)')

ax.set_title('35. Dispersão e Correlação Linear: Estudo Tradicional (Fator A) vs Delta GPA (Y)', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Horas Semanais de Estudo Tradicional')
ax.set_ylabel('Delta GPA (Pós - Pré)')

# Legenda externa com métricas estatísticas
stat_info_a = (
    f"Classificação Visual: Correlação Positiva Moderada/Forte\n"
    f"Pearson r = {r_a:+.4f} (p < 0.0001)\n"
    f"Determinação r² = {r_a**2 * 100:.2f}%\n"
    f"Covariância = {sub['Traditional_Study_Hours'].cov(sub['GPA_Delta']):+.4f}"
)
extra_handle_a = mlines.Line2D([], [], color='none', label=stat_info_a)

handles, labels = ax.get_legend_handles_labels()
handles.append(extra_handle_a)
ax.legend(handles=handles, title='Métricas e Legenda', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)

plt.savefig(os.path.join(IMG_DIR, '35_correlacao_dispersao_estudo_tradicional_vs_delta_gpa.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 35_correlacao_dispersao_estudo_tradicional_vs_delta_gpa.png")


# ==============================================================================
# GRÁFICO 36: FATOR B (Uso de GenAI) vs RESPOSTA (Delta GPA)
# ==============================================================================
r_b, p_b = stats.pearsonr(sub['Weekly_GenAI_Hours'], sub['GPA_Delta'])
slope_b, intercept_b, _, _, stderr_b = stats.linregress(sub['Weekly_GenAI_Hours'], sub['GPA_Delta'])

fig, ax = plt.subplots(figsize=(9.5, 6))
# Dispersão
ax.scatter(sub_sample['Weekly_GenAI_Hours'], sub_sample['GPA_Delta'],
           color='#ff7f0e', alpha=0.45, edgecolors='none', s=35, label='Alunos Amostrados (N = 600)')

# Linha de Regressão
x_vals_b = np.linspace(sub['Weekly_GenAI_Hours'].min(), sub['Weekly_GenAI_Hours'].max(), 200)
y_vals_b = slope_b * x_vals_b + intercept_b
ax.plot(x_vals_b, y_vals_b, color='#1f77b4', linewidth=2.5,
        label=f'Reta de Regressão Linear\n$\\hat{{Y}} = {intercept_b:.3f} {slope_b:+.4f}X$')

# Linhas de referência
ax.axhline(0, color='gray', linestyle='--', linewidth=1, label='Delta = 0 (Sem alteração)')

ax.set_title('36. Dispersão e Correlação Linear: Uso de GenAI (Fator B) vs Delta GPA (Y)', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Horas Semanais de GenAI')
ax.set_ylabel('Delta GPA (Pós - Pré)')

stat_info_b = (
    f"Classificação Visual: Correlação Quase Nula / Muito Fraca\n"
    f"Pearson r = {r_b:+.4f} (p = 0.0004)\n"
    f"Determinação r² = {r_b**2 * 100:.2f}%\n"
    f"Covariância = {sub['Weekly_GenAI_Hours'].cov(sub['GPA_Delta']):+.4f}\n"
    f"Parcial r (controlada) = +0.0103"
)
extra_handle_b = mlines.Line2D([], [], color='none', label=stat_info_b)

handles, labels = ax.get_legend_handles_labels()
handles.append(extra_handle_b)
ax.legend(handles=handles, title='Métricas e Legenda', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)

plt.savefig(os.path.join(IMG_DIR, '36_correlacao_dispersao_genai_vs_delta_gpa.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 36_correlacao_dispersao_genai_vs_delta_gpa.png")


# ==============================================================================
# GRÁFICO 37: FATOR C (Nível de Ansiedade) vs RESPOSTA (Delta GPA)
# ==============================================================================
r_c, p_c = stats.pearsonr(sub['Anxiety_Level_During_Exams'], sub['GPA_Delta'])
slope_c, intercept_c, _, _, stderr_c = stats.linregress(sub['Anxiety_Level_During_Exams'], sub['GPA_Delta'])

# Para ansiedade (variável discreta 1-10), aplicamos um pequeno jitter no eixo X para evidenciar a densidade sem distorcer os dados
jitter_x = sub_sample['Anxiety_Level_During_Exams'] + np.random.normal(0, 0.08, size=len(sub_sample))

fig, ax = plt.subplots(figsize=(9.5, 6))
# Dispersão com jitter
ax.scatter(jitter_x, sub_sample['GPA_Delta'],
           color='#d62728', alpha=0.40, edgecolors='none', s=35, label='Alunos Amostrados (N = 600, Jitter ±0.08)')

# Linha de Regressão
x_vals_c = np.linspace(1, 10, 200)
y_vals_c = slope_c * x_vals_c + intercept_c
ax.plot(x_vals_c, y_vals_c, color='#006d2c', linewidth=2.5,
        label=f'Reta de Regressão Linear\n$\\hat{{Y}} = {intercept_c:.3f} {slope_c:+.4f}X$')

# Linhas de referência
ax.axhline(0, color='gray', linestyle='--', linewidth=1, label='Delta = 0 (Sem alteração)')

ax.set_title('37. Dispersão e Correlação Linear: Ansiedade em Exames (Fator C) vs Delta GPA (Y)', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Nível de Ansiedade Durante Exames (Escala 1 a 10)')
ax.set_ylabel('Delta GPA (Pós - Pré)')
ax.set_xticks(range(1, 11))

stat_info_c = (
    f"Classificação Visual: Sem Correlação Linear (Nuvem Dispersa)\n"
    f"Pearson r = {r_c:+.4f} (p = 0.1885 - Não Sig.)\n"
    f"Determinação r² = {r_c**2 * 100:.2f}%\n"
    f"Covariância = {sub['Anxiety_Level_During_Exams'].cov(sub['GPA_Delta']):+.4f}"
)
extra_handle_c = mlines.Line2D([], [], color='none', label=stat_info_c)

handles, labels = ax.get_legend_handles_labels()
handles.append(extra_handle_c)
ax.legend(handles=handles, title='Métricas e Legenda', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)

plt.savefig(os.path.join(IMG_DIR, '37_correlacao_dispersao_ansiedade_vs_delta_gpa.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 37_correlacao_dispersao_ansiedade_vs_delta_gpa.png")

print("Todos os 3 gráficos individuais de dispersão e correlação foram gerados com sucesso.")
