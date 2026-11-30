"""
Script: Execução Formal do Projeto Fatorial 2^k * r (2^3 com r = 30 réplicas)
Técnica Obrigatória: Arranjo Fatorial Completo 2^3 com 30 Replicações Independentes (N = 240)
População-Alvo: Estudantes STEM Junior (N_pop = 3.279)
Destino: /home/wagner/pcc170/nova_entrega

Fatores e Níveis (medianas populacionais):
  - Fator A: Traditional_Study_Hours (Estudo Tradicional) -> (-) < 10.91 h | (+) >= 10.91 h
  - Fator B: Weekly_GenAI_Hours (Uso de GenAI)           -> (-) < 7.46 h  | (+) >= 7.46 h
  - Fator C: Anxiety_Level_During_Exams (Ansiedade)      -> (-) < 4.0     | (+) >= 4.0
Variável de Resposta:
  - Y: GPA_Delta (Ganho Acadêmico)

GUARDRAILS VISUAIS:
1. Gráficos 100% individuais (1 figura isolada por arquivo).
2. Legendas sempre posicionadas FORA da área dos gráficos (bbox_to_anchor externo).
3. Rótulos, p-valores e intervalos de confiança 100% dinâmicos a partir dos cálculos.
"""

import os
import json
import numpy as np
import pandas as pd
import scipy.stats as stats
import matplotlib.pyplot as plt
import matplotlib.lines as mlines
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
N_pop = len(sub)

# Limiares objetivos (Medianas)
med_A = float(sub['Traditional_Study_Hours'].median())
med_B = float(sub['Weekly_GenAI_Hours'].median())
med_C = float(sub['Anxiety_Level_During_Exams'].median())

sub['A'] = np.where(sub['Traditional_Study_Hours'] >= med_A, 1, -1)
sub['B'] = np.where(sub['Weekly_GenAI_Hours'] >= med_B, 1, -1)
sub['C'] = np.where(sub['Anxiety_Level_During_Exams'] >= med_C, 1, -1)

# Amostragem Experimental de r = 30 réplicas independentes por célula
r = 30
k = 3
n_treatments = 2**k  # 8
n_total = n_treatments * r  # 240

sample_cells = []
for (a, b, c), grp in sub.groupby(['A', 'B', 'C']):
    if len(grp) < r:
        raise ValueError(f"Célula ({a}, {b}, {c}) possui apenas {len(grp)} registros (< {r}).")
    sample_cells.append(grp.sample(n=r, random_state=123))

exp_df = pd.concat(sample_cells).reset_index(drop=True)

# Notação e ordem padrão de Yates
yates_labels = ['(1)', 'a', 'b', 'ab', 'c', 'ac', 'bc', 'abc']
yates_tuples = [(-1,-1,-1), (1,-1,-1), (-1,1,-1), (1,1,-1), (-1,-1,1), (1,-1,1), (-1,1,1), (1,1,1)]

treatment_records = []
cell_groups = []
for idx, (lbl, (a, b, c)) in enumerate(zip(yates_labels, yates_tuples), 1):
    cell_data = exp_df[(exp_df['A'] == a) & (exp_df['B'] == b) & (exp_df['C'] == c)]
    y_vals = cell_data['GPA_Delta'].values
    cell_groups.append(y_vals)
    treatment_records.append({
        'run_order': idx,
        'treatment_yates': lbl,
        'A_study': '+' if a == 1 else '-',
        'B_genai': '+' if b == 1 else '-',
        'C_anxiety': '+' if c == 1 else '-',
        'n_replicates': int(len(y_vals)),
        'replicates_y': [round(float(v), 4) for v in y_vals],
        'total_Y': round(float(y_vals.sum()), 4),
        'mean_Y': round(float(y_vals.mean()), 4),
        'var_s2': round(float(y_vals.var(ddof=1)), 6),
        'std_s': round(float(y_vals.std(ddof=1)), 4),
        'min_Y': round(float(y_vals.min()), 4),
        'max_Y': round(float(y_vals.max()), 4),
        'range_Y': round(float(y_vals.max() - y_vals.min()), 4)
    })

df_treatments = pd.DataFrame(treatment_records)

# Matriz de Sinais X (8 x 8) na ordem padrão de Yates
X = np.array([
    [1, -1, -1,  1, -1,  1,  1, -1],  # (1)
    [1,  1, -1, -1, -1, -1,  1,  1],  # a
    [1, -1,  1, -1, -1,  1, -1,  1],  # b
    [1,  1,  1,  1, -1, -1, -1, -1],  # ab
    [1, -1, -1,  1,  1, -1, -1,  1],  # c
    [1,  1, -1, -1,  1,  1, -1, -1],  # ac
    [1, -1,  1, -1,  1, -1,  1, -1],  # bc
    [1,  1,  1,  1,  1,  1,  1,  1]   # abc
])

# Usar totais exatos não arredondados para máxima precisão numérica
y_totals_exact = np.array([float(g.sum()) for g in cell_groups])
contrasts = X.T @ y_totals_exact

# Efeitos fatoriais: Efeito = Contraste / (2^(k-1) * r) = Contraste / (4 * 30) = Contraste / 120
effects = contrasts / (4.0 * r)
effects[0] = contrasts[0] / (8.0 * r)  # Média Geral

# Somas de Quadrados: SS = Contraste^2 / (2^k * r) = Contraste^2 / (8 * 30) = Contraste^2 / 240
ss = (contrasts**2) / (8.0 * r)

# SS Total e SS Erro
all_y = exp_df['GPA_Delta'].values
ss_total = float(np.sum((all_y - all_y.mean())**2))
ss_treatments = float(np.sum(ss[1:]))
ss_error = float(np.sum([np.sum((g - g.mean())**2) for g in cell_groups]))

df_treat = 7
df_error = 8 * (r - 1)  # 8 * 29 = 232
df_total = 8 * r - 1    # 239

ms_treat = ss_treatments / df_treat
ms_error = ss_error / df_error

f_model = ms_treat / ms_error
p_model = float(1.0 - stats.f.cdf(f_model, df_treat, df_error))

f_stats = (ss[1:] / 1.0) / ms_error
p_values = [float(1.0 - stats.f.cdf(f, 1, df_error)) for f in f_stats]

se_effect = float(np.sqrt(ms_error / (2.0 * r)))
t_crit = float(stats.t.ppf(1.0 - 0.05/2, df_error))
f_crit = float(stats.f.ppf(1.0 - 0.05, 1, df_error))
ci_effect_margin = t_crit * se_effect

# Diagnóstico de Pressupostos da ANOVA
residuals = np.concatenate([g - g.mean() for g in cell_groups])
shapiro_stat, shapiro_p = stats.shapiro(residuals)
levene_stat, levene_p = stats.levene(*cell_groups)

r_squared = (ss_treatments / ss_total) * 100.0
r_squared_adj = (1.0 - (ms_error / (ss_total / df_total))) * 100.0

effects_names = ['A (Estudo Tradicional)', 'B (Uso de GenAI)', 'AB (Estudo x GenAI)',
                 'C (Ansiedade)', 'AC (Estudo x Ansiedade)', 'BC (GenAI x Ansiedade)',
                 'ABC (Interação Tríplice)']

anova_rows = []
for idx, name in enumerate(effects_names):
    eff = float(effects[idx + 1])
    t_val = eff / se_effect
    anova_rows.append({
        'Fonte de Variação': name,
        'Contraste': round(float(contrasts[idx + 1]), 4),
        'Efeito Estimado': round(eff, 4),
        'IC 95% Inferior': round(eff - ci_effect_margin, 4),
        'IC 95% Superior': round(eff + ci_effect_margin, 4),
        't Calculado': round(float(t_val), 4),
        'Soma de Quadrados (SS)': round(float(ss[idx + 1]), 6),
        'Graus de Liberdade (GL)': 1,
        'Quadrado Médio (MS)': round(float(ss[idx + 1]), 6),
        'F Calculado': round(float(f_stats[idx]), 4),
        'p-valor': float(p_values[idx]),
        'Percentual da Variância (%)': round(float((ss[idx + 1] / ss_total) * 100), 2),
        'Significância (alpha=0.05)': 'Sim (p < 0.05)' if p_values[idx] < 0.05 else 'Não'
    })

df_anova = pd.DataFrame(anova_rows)

anova_summary = {
    'projeto': 'Fatorial 2^3 com 30 repetições (r = 30)',
    'populacao_stem_junior': int(N_pop),
    'limiares_medianas': {
        'A_Traditional_Study_Hours': round(med_A, 4),
        'B_Weekly_GenAI_Hours': round(med_B, 4),
        'C_Anxiety_Level_During_Exams': round(med_C, 4)
    },
    'r_replicates': r,
    'N_total': n_total,
    'media_global_Y': round(float(effects[0]), 4),
    'ss_total': round(ss_total, 6),
    'ss_tratamentos': round(ss_treatments, 6),
    'ms_tratamentos': round(ms_treat, 6),
    'df_tratamentos': df_treat,
    'f_modelo': round(float(f_model), 4),
    'p_modelo': p_model,
    'ss_erro': round(ss_error, 6),
    'ms_erro': round(ms_error, 6),
    'df_erro': df_error,
    'df_total': df_total,
    'se_efeito': round(se_effect, 6),
    'ic95_margem_efeito': round(ci_effect_margin, 4),
    't_critico_alpha05': round(t_crit, 4),
    'f_critico_alpha05': round(f_crit, 4),
    'r_squared_percent': round(r_squared, 2),
    'r_squared_adj_percent': round(r_squared_adj, 2),
    'diagnostico_pressupostos': {
        'shapiro_wilk_residuos_W': round(float(shapiro_stat), 4),
        'shapiro_wilk_p': float(shapiro_p),
        'levene_homocedasticidade_F': round(float(levene_stat), 4),
        'levene_p': float(levene_p)
    },
    'anova_table': anova_rows,
    'treatments_table': treatment_records
}

with open(os.path.join(OUTPUT_DIR, 'projeto_fatorial_2k_r30_resultados.json'), 'w', encoding='utf-8') as f:
    json.dump(anova_summary, f, indent=2, ensure_ascii=False)

df_anova.to_csv(os.path.join(OUTPUT_DIR, 'tabela_anova_projeto_fatorial_2k_r30.csv'), index=False)
df_treatments.to_csv(os.path.join(OUTPUT_DIR, 'tabela_tratamentos_projeto_fatorial_2k_r30.csv'), index=False)
exp_df.to_csv(os.path.join(OUTPUT_DIR, 'amostra_experimental_240_alunos.csv'), index=False)

print(f"Cálculos analíticos do projeto fatorial 2^3 x 30 (N={n_total}) concluídos com sucesso.")
print(f"MS_erro = {ms_error:.6f} | SE_efeito = {se_effect:.4f} | IC95% efeito = ±{ci_effect_margin:.4f} | R² = {r_squared:.2f}% | F_modelo = {f_model:.4f} (p={p_model:.2e})")

# ==============================================================================
# GERAÇÃO DE GRÁFICOS DO PROJETO FATORIAL r = 30 COM GUARDRAILS:
# Gráfico 52: Gráfico de Efeitos Principais (Main Effects Plot: A, B, C)
# Gráfico 53: Gráfico de Interação Bidimensional A x B
# Gráfico 54: Gráfico de Interação Bidimensional B x C
# Gráfico 55: Pareto dos Efeitos Padronizados (t-ratio)
# Gráfico 56: Boxplot + Dispersão das 30 Réplicas nos 8 Tratamentos (N = 240)
# Gráfico 57: Comparativo Histórico r=10 vs r=30 (Efeitos e IC 95%)
# ==============================================================================
print("Iniciando geração de gráficos individuais do projeto fatorial r = 30...")

def fmt_p(p):
    return "p < 0.001" if p < 0.001 else f"p = {p:.3f}"

# GRÁFICO 52: Gráfico de Efeitos Principais (Main Effects Plot: A, B, C) com Barras de IC (95%)
fig, ax = plt.subplots(figsize=(10, 5.5))
mean_A_minus = exp_df[exp_df['A'] == -1]['GPA_Delta'].mean()
mean_A_plus  = exp_df[exp_df['A'] ==  1]['GPA_Delta'].mean()
mean_B_minus = exp_df[exp_df['B'] == -1]['GPA_Delta'].mean()
mean_B_plus  = exp_df[exp_df['B'] ==  1]['GPA_Delta'].mean()
mean_C_minus = exp_df[exp_df['C'] == -1]['GPA_Delta'].mean()
mean_C_plus  = exp_df[exp_df['C'] ==  1]['GPA_Delta'].mean()

# Cada ponto é média de 4 * r = 120 observações
n_per_level = 4.0 * r
ci_main_margin = t_crit * np.sqrt(ms_error / n_per_level)

ax.errorbar([1, 2], [mean_A_minus, mean_A_plus], yerr=ci_main_margin, fmt='-o', linewidth=2.5,
            capsize=6, capthick=1.5, color='#2ca02c', ecolor='#2ca02c', markersize=8,
            label=f'Fator A: Estudo (Efeito = {effects[1]:+.4f}, {fmt_p(p_values[0])})')
ax.errorbar([3, 4], [mean_B_minus, mean_B_plus], yerr=ci_main_margin, fmt='-s', linewidth=2.5,
            capsize=6, capthick=1.5, color='#1f77b4', ecolor='#1f77b4', markersize=8,
            label=f'Fator B: GenAI (Efeito = {effects[2]:+.4f}, {fmt_p(p_values[1])})')
ax.errorbar([5, 6], [mean_C_minus, mean_C_plus], yerr=ci_main_margin, fmt='-^', linewidth=2.5,
            capsize=6, capthick=1.5, color='#d62728', ecolor='#d62728', markersize=8,
            label=f'Fator C: Ansiedade (Efeito = {effects[4]:+.4f}, {fmt_p(p_values[3])})')

ax.axhline(effects[0], color='black', linestyle='--', linewidth=1.2, label=f'Média Global $\\bar{{Y}} = {effects[0]:.4f}$')
ax.set_title('52. Gráfico de Efeitos Principais com Intervalos de Confiança de 95% ($r = 30, N = 240$)', fontsize=13, weight='bold', pad=15)
ax.set_ylabel(f'Delta GPA Médio com IC 95% (±{ci_main_margin:.3f})')
ax.set_xticks([1, 2, 3, 4, 5, 6])
ax.set_xticklabels(['A (-)', 'A (+)', 'B (-)', 'B (+)', 'C (-)', 'C (+)'])

ci_legend_main = mlines.Line2D([], [], color='black', marker='|', linestyle='None', markersize=9,
                               label=f'Barra de IC 95% (±{ci_main_margin:.4f}, $t_{{crit}}={t_crit:.3f}$)')
handles_52, labels_52 = ax.get_legend_handles_labels()
handles_52.append(ci_legend_main)
ax.legend(handles=handles_52, title='Fatores e Estatística', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)
plt.savefig(os.path.join(IMG_DIR, '52_fatorial_r30_efeitos_principais.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 52_fatorial_r30_efeitos_principais.png")

# GRÁFICO 53: Gráfico de Interação Bidimensional A x B com Barras de IC (95%)
fig, ax = plt.subplots(figsize=(10, 5.5))
ab_grid = exp_df.groupby(['A', 'B'])['GPA_Delta'].mean().unstack()

# Cada ponto de interação bidimensional tem 2 * r = 60 observações
n_per_inter = 2.0 * r
ci_inter_margin = t_crit * np.sqrt(ms_error / n_per_inter)

x_pos_1 = [0.95, 1.95]
x_pos_2 = [1.05, 2.05]

ax.errorbar(x_pos_1, [ab_grid.loc[-1, -1], ab_grid.loc[1, -1]], yerr=ci_inter_margin,
            fmt='-o', linewidth=2.5, capsize=6, capthick=1.5, color='#1f77b4', ecolor='#1f77b4', markersize=8,
            label=f'GenAI Baixo B(-) (< {med_B:.2f}h)')
ax.errorbar(x_pos_2, [ab_grid.loc[-1, 1], ab_grid.loc[1, 1]], yerr=ci_inter_margin,
            fmt='--s', linewidth=2.5, capsize=6, capthick=1.5, color='#ff7f0e', ecolor='#ff7f0e', markersize=8,
            label=f'GenAI Alto B(+) (>= {med_B:.2f}h)')

ax.set_title(f'53. Gráfico de Interação A x B com IC 95% ($r = 30$, Efeito AB = {effects[3]:+.4f}, {fmt_p(p_values[2])})', fontsize=12.5, weight='bold', pad=15)
ax.set_ylabel(f'Delta GPA Médio com IC 95% (±{ci_inter_margin:.3f})')
ax.set_xticks([1, 2])
ax.set_xticklabels([f'Estudo Baixo A(-)\n(< {med_A:.2f}h)', f'Estudo Alto A(+)\n(>= {med_A:.2f}h)'])
ax.set_xlim(0.7, 2.3)

ci_legend_inter = mlines.Line2D([], [], color='black', marker='|', linestyle='None', markersize=9,
                                label=f'Barra de IC 95% (±{ci_inter_margin:.4f}, $n=60$/ponto)')
handles_53, labels_53 = ax.get_legend_handles_labels()
handles_53.append(ci_legend_inter)
ax.legend(handles=handles_53, title='Nível de GenAI (Fator B)', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)

plt.savefig(os.path.join(IMG_DIR, '53_fatorial_r30_interacao_a_vs_b.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 53_fatorial_r30_interacao_a_vs_b.png")

# GRÁFICO 54: Gráfico de Interação Bidimensional B x C com Barras de IC (95%)
fig, ax = plt.subplots(figsize=(10, 5.5))
bc_grid = exp_df.groupby(['B', 'C'])['GPA_Delta'].mean().unstack()

ax.errorbar(x_pos_1, [bc_grid.loc[-1, -1], bc_grid.loc[1, -1]], yerr=ci_inter_margin,
            fmt='-o', linewidth=2.5, capsize=6, capthick=1.5, color='#2ca02c', ecolor='#2ca02c', markersize=8,
            label=f'Ansiedade Baixa C(-) (< {med_C:.1f})')
ax.errorbar(x_pos_2, [bc_grid.loc[-1, 1], bc_grid.loc[1, 1]], yerr=ci_inter_margin,
            fmt='--^', linewidth=2.5, capsize=6, capthick=1.5, color='#d62728', ecolor='#d62728', markersize=8,
            label=f'Ansiedade Alta C(+) (>= {med_C:.1f})')

ax.set_title(f'54. Gráfico de Interação B x C com IC 95% ($r = 30$, Efeito BC = {effects[6]:+.4f}, {fmt_p(p_values[5])})', fontsize=12.5, weight='bold', pad=15)
ax.set_ylabel(f'Delta GPA Médio com IC 95% (±{ci_inter_margin:.3f})')
ax.set_xticks([1, 2])
ax.set_xticklabels([f'GenAI Baixo B(-)\n(< {med_B:.2f}h)', f'GenAI Alto B(+)\n(>= {med_B:.2f}h)'])
ax.set_xlim(0.7, 2.3)

handles_54, labels_54 = ax.get_legend_handles_labels()
handles_54.append(ci_legend_inter)
ax.legend(handles=handles_54, title='Nível de Ansiedade (Fator C)', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)

plt.savefig(os.path.join(IMG_DIR, '54_fatorial_r30_interacao_b_vs_c.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 54_fatorial_r30_interacao_b_vs_c.png")

# GRÁFICO 55: Diagrama de Pareto dos Efeitos Padronizados (t-ratio)
fig, ax = plt.subplots(figsize=(10, 5.5))
t_effects = np.abs(effects[1:]) / se_effect

pareto_df = pd.DataFrame({
    'Efeito': effects_names,
    't_calc': t_effects,
    'sig': [p < 0.05 for p in p_values]
}).sort_values(by='t_calc', ascending=True)

bar_colors = ['#2171b5' if s else '#9ecae1' for s in pareto_df['sig']]
bars_p = ax.barh(pareto_df['Efeito'], pareto_df['t_calc'], color=bar_colors, edgecolor='black', height=0.6)
ax.axvline(t_crit, color='#cb181d', linestyle='--', linewidth=2, label=f'Limiar Crítico $t_{{0.025, {df_error}}} = {t_crit:.3f}$ ($\\alpha = 0.05$)')

for bar in bars_p:
    w = bar.get_width()
    ax.text(w + 0.12, bar.get_y() + bar.get_height()/2.0, f'{w:.2f}', va='center', fontsize=9.5, weight='bold')

ax.set_xlim(0, max(pareto_df['t_calc'].max(), t_crit) * 1.15)
ax.set_title('55. Diagrama de Pareto dos Efeitos Padronizados ($|t_{\\text{calculado}}|$, $r = 30$)', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Estatística $|t|$ Padronizada')

sig_patch = mpatches.Patch(color='#2171b5', label='Significativo ($p < 0.05$)')
nonsig_patch = mpatches.Patch(color='#9ecae1', label='Não Significativo ($p \\geq 0.05$)')
handles_55, labels_55 = ax.get_legend_handles_labels()
handles_55.extend([sig_patch, nonsig_patch])
ax.legend(handles=handles_55, title='Critério de Significância', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)

plt.savefig(os.path.join(IMG_DIR, '55_fatorial_r30_pareto_efeitos.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 55_fatorial_r30_pareto_efeitos.png")

# GRÁFICO 56: Gráfico Fatorial de Tratamentos com Dispersão das 30 Réplicas
fig, ax = plt.subplots(figsize=(11.5, 6))
exp_df['Tratamento_Nome'] = 'A(' + exp_df['A'].map({1:'+', -1:'-'}) + ') B(' + exp_df['B'].map({1:'+', -1:'-'}) + ') C(' + exp_df['C'].map({1:'+', -1:'-'}) + ')'
order_names = ['A(-) B(-) C(-)', 'A(+) B(-) C(-)', 'A(-) B(+) C(-)', 'A(+) B(+) C(-)',
               'A(-) B(-) C(+)', 'A(+) B(-) C(+)', 'A(-) B(+) C(+)', 'A(+) B(+) C(+)']

palette_treats = ['#e41a1c' if 'A(-)' in nm else '#377eb8' for nm in order_names]
sns.boxplot(data=exp_df, x='Tratamento_Nome', y='GPA_Delta', order=order_names, hue='Tratamento_Nome',
            palette=palette_treats, legend=False, ax=ax, width=0.55, showmeans=True,
            meanprops={"marker":"D", "markerfacecolor":"yellow", "markeredgecolor":"black", "markersize":"8"})
sns.stripplot(data=exp_df, x='Tratamento_Nome', y='GPA_Delta', order=order_names, color='black', alpha=0.5, jitter=0.22, size=4.2, ax=ax)

ax.axhline(0, color='gray', linestyle='--', linewidth=1)
ax.set_title('56. Desempenho e Dispersão das 30 Réplicas nos 8 Tratamentos ($N = 240$)', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Tratamento Fatorial: A(Estudo) B(GenAI) C(Ansiedade)')
ax.set_ylabel('Delta GPA (Y)')
ax.tick_params(axis='x', rotation=25)

patch_min = mpatches.Patch(color='#e41a1c', label='Tratamentos A(-) (Estudo Baixo)')
patch_pls = mpatches.Patch(color='#377eb8', label='Tratamentos A(+) (Estudo Alto)')
marker_mean = mlines.Line2D([], [], color='yellow', marker='D', markeredgecolor='black', linestyle='None', markersize=8, label='Média Amostral (r = 30)')
point_rep = mlines.Line2D([], [], color='black', marker='o', linestyle='None', markersize=4.5, alpha=0.5, label='Réplicas Individuais (r = 30)')

ax.legend(handles=[patch_min, patch_pls, marker_mean, point_rep], title='Componentes Experimentais',
          bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)

plt.savefig(os.path.join(IMG_DIR, '56_fatorial_r30_dispersao_replicas_8_tratamentos.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 56_fatorial_r30_dispersao_replicas_8_tratamentos.png")

# GRÁFICO 57: Comparativo Histórico r=10 vs r=30 (Efeitos Estimados e IC 95%)
r10_json_path = os.path.join(OUTPUT_DIR, 'projeto_fatorial_2k_r10_resultados.json')
if os.path.exists(r10_json_path):
    with open(r10_json_path, 'r', encoding='utf-8') as f:
        r10_data = json.load(f)
    r10_se = np.sqrt(r10_data['ms_erro'] / (2.0 * 10.0))
    r10_tcrit = stats.t.ppf(1.0 - 0.05/2, r10_data['df_erro'])
    r10_ci = r10_tcrit * r10_se

    fig, ax = plt.subplots(figsize=(10.5, 6))
    y_idx = np.arange(len(effects_names))[::-1]
    eff_r10 = [row['Efeito Estimado'] for row in r10_data['anova_table']]
    eff_r30 = [row['Efeito Estimado'] for row in anova_rows]

    ax.errorbar(eff_r10, y_idx + 0.14, xerr=r10_ci, fmt='o', color='#7f7f7f', ecolor='#7f7f7f',
                capsize=5, markersize=7, linewidth=2, label=f'Histórico r = 10 (N = 80, IC ±{r10_ci:.4f})')
    ax.errorbar(eff_r30, y_idx - 0.14, xerr=ci_effect_margin, fmt='s', color='#1f77b4', ecolor='#1f77b4',
                capsize=5, markersize=7, linewidth=2, label=f'Atual r = 30 (N = 240, IC ±{ci_effect_margin:.4f})')

    ax.axvline(0, color='#cb181d', linestyle='--', linewidth=1.5, label='Efeito Nulo ($0.000$)')
    ax.set_yticks(y_idx)
    ax.set_yticklabels(effects_names)
    ax.set_xlabel('Efeito Estimado no $\\Delta$GPA com Intervalo de Confiança de 95%')
    ax.set_title('57. Comparativo Histórico: Efeitos e Precisão ($r = 10$ vs $r = 30$)', fontsize=13, weight='bold', pad=15)
    ax.legend(title='Rodada Experimental', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)

    plt.savefig(os.path.join(IMG_DIR, '57_comparativo_r10_vs_r30_efeitos_ic95.png'), dpi=300, bbox_inches='tight')
    plt.close(fig)
    print("Gerado: 57_comparativo_r10_vs_r30_efeitos_ic95.png")

print("Todos os gráficos do projeto fatorial 2^3 x 30 foram gerados com guardrails atendidos.")
