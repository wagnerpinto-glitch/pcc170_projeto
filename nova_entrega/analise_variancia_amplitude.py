"""
Script: Cálculo de Variância e Amplitude (Global e por Tratamento) para o Projeto Fatorial 2^k * r
População: Alunos STEM Junior (N = 3.279)
Destino: /home/wagner/pcc170/nova_entrega

Métricas adicionadas:
- Variância Amostral (s²)
- Amplitude Total (Range = Max - Min)
- Amplitude Interquartil (IQR = Q3 - Q1)
- Coeficiente de Variação (CV%)
- Teste de Homogeneidade de Variâncias (Levene e Bartlett)

GUARDRAILS VISUAIS:
1. Gráficos 100% individuais (1 figura por arquivo).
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

factors_dict = {
    'GPA_Delta': 'Variável de Resposta Y (Delta GPA)',
    'Traditional_Study_Hours': 'Fator A (Estudo Tradicional)',
    'Weekly_GenAI_Hours': 'Fator B (Horas GenAI)',
    'Anxiety_Level_During_Exams': 'Fator C (Nível de Ansiedade)'
}

dispersion_global = {}
for col, label in factors_dict.items():
    s = sub[col]
    mean = float(s.mean())
    var = float(s.var())
    std = float(s.std())
    min_v = float(s.min())
    max_v = float(s.max())
    amp = float(max_v - min_v)
    q1 = float(s.quantile(0.25))
    q3 = float(s.quantile(0.75))
    iqr = float(q3 - q1)
    cv = float((std / mean) * 100) if mean != 0 else np.nan
    dispersion_global[col] = {
        'label': label,
        'mean': round(mean, 4),
        'median': round(float(s.median()), 4),
        'variance_s2': round(var, 4),
        'std_dev_s': round(std, 4),
        'min': round(min_v, 4),
        'max': round(max_v, 4),
        'range_amplitude_total': round(amp, 4),
        'q1_25': round(q1, 4),
        'q3_75': round(q3, 4),
        'iqr_amplitude_interquartil': round(iqr, 4),
        'cv_percent': round(cv, 2)
    }

# Estratificação Fatorial 2^3
med_A = float(sub['Traditional_Study_Hours'].median())
med_B = float(sub['Weekly_GenAI_Hours'].median())
med_C = float(sub['Anxiety_Level_During_Exams'].median())

sub['A_Study'] = np.where(sub['Traditional_Study_Hours'] >= med_A, '+', '-')
sub['B_GenAI'] = np.where(sub['Weekly_GenAI_Hours'] >= med_B, '+', '-')
sub['C_Anxiety'] = np.where(sub['Anxiety_Level_During_Exams'] >= med_C, '+', '-')
sub['Tratamento_2k'] = 'A(' + sub['A_Study'] + ') B(' + sub['B_GenAI'] + ') C(' + sub['C_Anxiety'] + ')'

treat_dispersion = {}
for trt, grp in sub.groupby('Tratamento_2k'):
    s = grp['GPA_Delta']
    var = float(s.var())
    std = float(s.std())
    min_v = float(s.min())
    max_v = float(s.max())
    amp = float(max_v - min_v)
    q1 = float(s.quantile(0.25))
    q3 = float(s.quantile(0.75))
    treat_dispersion[trt] = {
        'n_replicates': int(len(s)),
        'mean': round(float(s.mean()), 4),
        'median': round(float(s.median()), 4),
        'variance_s2': round(var, 4),
        'std_dev_s': round(std, 4),
        'min': round(min_v, 4),
        'max': round(max_v, 4),
        'range_amplitude_total': round(amp, 4),
        'iqr_amplitude_interquartil': round(float(q3 - q1), 4),
        'cv_percent': round(float((std / s.mean()) * 100), 2)
    }

# Testes de Homogeneidade de Variâncias
groups = [grp['GPA_Delta'].values for _, grp in sub.groupby('Tratamento_2k')]
levene_test = stats.levene(*groups)
bartlett_test = stats.bartlett(*groups)

dispersion_results = {
    'global_dispersion_metrics': dispersion_global,
    'treatments_2k_dispersion': treat_dispersion,
    'variance_homogeneity_tests': {
        'levene': {'stat': float(levene_test.statistic), 'p_value': float(levene_test.pvalue)},
        'bartlett': {'stat': float(bartlett_test.statistic), 'p_value': float(bartlett_test.pvalue)}
    }
}

with open(os.path.join(OUTPUT_DIR, 'variancia_amplitude_fatores_stem_junior.json'), 'w', encoding='utf-8') as f:
    json.dump(dispersion_results, f, indent=2, ensure_ascii=False)

# Exportar CSV por Tratamento
df_treat_csv = pd.DataFrame(treat_dispersion).T
df_treat_csv.index.name = 'Tratamento_2k'
df_treat_csv.to_csv(os.path.join(OUTPUT_DIR, 'tabela_variancia_amplitude_tratamentos_2k.csv'))

print("JSON e CSV de variância e amplitude exportados com sucesso.")

# ==============================================================================
# GERAÇÃO DE NOVOS GRÁFICOS COM GUARDRAILS:
# Gráfico 29: Variância e Desvio Padrão nos 8 Tratamentos
# Gráfico 30: Amplitude Total (Range) vs Amplitude Interquartil (IQR) nos 8 Tratamentos
# ==============================================================================
print("Gerando gráficos dedicados a variância e amplitude...")

order_trts = sorted(treat_dispersion.keys())

# GRÁFICO 29: Variâncias Amostrais (s²) nos 8 Tratamentos do Projeto Fatorial 2^3
fig, ax = plt.subplots(figsize=(10, 5.5))
var_vals = [treat_dispersion[t]['variance_s2'] for t in order_trts]
bar_colors = ['#e41a1c' if 'A(-)' in t else '#377eb8' for t in order_trts]

bars = ax.bar(range(len(order_trts)), var_vals, color=bar_colors, edgecolor='black', width=0.6)
ax.axhline(sub['GPA_Delta'].var(), color='black', linestyle='--', linewidth=1.5,
           label=f'Variância Global Pooled ($s^2 = {sub["GPA_Delta"].var():.4f}$)')

for bar in bars:
    yval = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2.0, yval + 0.001, f'{yval:.4f}', ha='center', va='bottom', fontsize=9.5, weight='bold')

ax.set_title('29. Variância Amostral ($s^2$) de Delta GPA nos 8 Tratamentos ($2^3$)', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Tratamento Fatorial: A(Estudo) B(GenAI) C(Ansiedade)')
ax.set_ylabel('Variância Amostral ($s^2$) da Resposta')
ax.set_xticks(range(len(order_trts)))
ax.set_xticklabels(order_trts, rotation=25, ha='right')

patch_a_min = mpatches.Patch(color='#e41a1c', label='Nível Baixo A(-) (Estudo < 10.9h)')
patch_a_plus = mpatches.Patch(color='#377eb8', label='Nível Alto A(+) (Estudo >= 10.9h)')
pooled_line = plt.Line2D([0], [0], color='black', linestyle='--', linewidth=1.5, label='Variância Global (Pooled)')
ax.legend(handles=[patch_a_min, patch_a_plus, pooled_line], title='Classificação / Referência',
          bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)

plt.savefig(os.path.join(IMG_DIR, '29_variancia_amostral_8_tratamentos.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 29_variancia_amostral_8_tratamentos.png")

# GRÁFICO 30: Amplitude Total (Max - Min) vs Amplitude Interquartil (IQR) nos Tratamentos
fig, ax = plt.subplots(figsize=(10.5, 5.5))
df_amp_plot = pd.DataFrame({
    'Tratamento': order_trts,
    'Amplitude Total (Max - Min)': [treat_dispersion[t]['range_amplitude_total'] for t in order_trts],
    'Amplitude Interquartil (IQR)': [treat_dispersion[t]['iqr_amplitude_interquartil'] for t in order_trts]
})
df_amp_melted = df_amp_plot.melt(id_vars='Tratamento', var_name='Tipo de Amplitude', value_name='Valor')

sns.barplot(data=df_amp_melted, x='Tratamento', y='Valor', hue='Tipo de Amplitude', palette=['#ff7f00', '#4daf4a'], ax=ax, edgecolor='black')
ax.set_title('30. Amplitude Total vs Amplitude Interquartil (IQR) nos 8 Tratamentos', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Tratamento Fatorial: A(Estudo) B(GenAI) C(Ansiedade)')
ax.set_ylabel('Amplitude (Pontos de Delta GPA)')
ax.tick_params(axis='x', rotation=25)
ax.legend(title='Métrica de Amplitude', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)

plt.savefig(os.path.join(IMG_DIR, '30_amplitude_total_vs_iqr_8_tratamentos.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 30_amplitude_total_vs_iqr_8_tratamentos.png")

print("Análise de variância e amplitude finalizada com sucesso.")
