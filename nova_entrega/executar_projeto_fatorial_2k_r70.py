"""
Script: Análise fatorial exploratória de dados observacionais (2^3, 70 observações/célula)
População-Alvo: Estudantes STEM Junior (N_pop = 3.279)
Destino: /home/wagner/pcc170/nova_entrega

Fatores e Níveis (medianas populacionais fixas em todas as rodadas):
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

CSV_PATH   = '/home/wagner/pcc170/csv/ai_student_impact_dataset.csv'
OUTPUT_DIR = '/home/wagner/pcc170/nova_entrega'
IMG_DIR    = os.path.join(OUTPUT_DIR, 'figures')
os.makedirs(IMG_DIR, exist_ok=True)

df = pd.read_csv(CSV_PATH)
df['GPA_Delta'] = df['Post_Semester_GPA'] - df['Pre_Semester_GPA']

sub    = df[(df['Major_Category'] == 'STEM') & (df['Year_of_Study'] == 'Junior')].copy()
N_pop  = len(sub)

med_A = float(sub['Traditional_Study_Hours'].median())
med_B = float(sub['Weekly_GenAI_Hours'].median())
med_C = float(sub['Anxiety_Level_During_Exams'].median())

sub['A'] = np.where(sub['Traditional_Study_Hours']     >= med_A, 1, -1)
sub['B'] = np.where(sub['Weekly_GenAI_Hours']           >= med_B, 1, -1)
sub['C'] = np.where(sub['Anxiety_Level_During_Exams']   >= med_C, 1, -1)

# 70 observações amostradas por célula; não são execuções experimentais independentes.
r            = 70
k            = 3
n_treatments = 2**k   # 8
n_total      = n_treatments * r  # 560

sample_cells = []
for (a, b, c), grp in sub.groupby(['A', 'B', 'C']):
    if len(grp) < r:
        raise ValueError(f"Célula ({a},{b},{c}) tem apenas {len(grp)} registros (< {r}).")
    sample_cells.append(grp.sample(n=r, random_state=123))

exp_df = pd.concat(sample_cells).reset_index(drop=True)

yates_labels = ['(1)', 'a', 'b', 'ab', 'c', 'ac', 'bc', 'abc']
yates_tuples = [(-1,-1,-1),(1,-1,-1),(-1,1,-1),(1,1,-1),(-1,-1,1),(1,-1,1),(-1,1,1),(1,1,1)]

treatment_records = []
cell_groups = []
for idx, (lbl, (a, b, c)) in enumerate(zip(yates_labels, yates_tuples), 1):
    cell_data = exp_df[(exp_df['A']==a) & (exp_df['B']==b) & (exp_df['C']==c)]
    y_vals = cell_data['GPA_Delta'].values
    cell_groups.append(y_vals)
    treatment_records.append({
        'yates_order': idx,
        'treatment_yates': lbl,
        'experiment_execution_order': None,
        'A_study':   '+' if a == 1 else '-',
        'B_genai':   '+' if b == 1 else '-',
        'C_anxiety': '+' if c == 1 else '-',
        'n_observations': int(len(y_vals)),
        'observed_y': [round(float(v), 4) for v in y_vals],
        'total_Y': round(float(y_vals.sum()), 4),
        'mean_Y':  round(float(y_vals.mean()), 4),
        'var_s2':  round(float(y_vals.var(ddof=1)), 6),
        'std_s':   round(float(y_vals.std(ddof=1)), 4),
        'min_Y':   round(float(y_vals.min()), 4),
        'max_Y':   round(float(y_vals.max()), 4),
        'range_Y': round(float(y_vals.max() - y_vals.min()), 4)
    })

df_treatments = pd.DataFrame(treatment_records)

# Matriz de sinais X (8x8)
X = np.array([
    [1,-1,-1, 1,-1, 1, 1,-1],
    [1, 1,-1,-1,-1,-1, 1, 1],
    [1,-1, 1,-1,-1, 1,-1, 1],
    [1, 1, 1, 1,-1,-1,-1,-1],
    [1,-1,-1, 1, 1,-1,-1, 1],
    [1, 1,-1,-1, 1, 1,-1,-1],
    [1,-1, 1,-1, 1,-1, 1,-1],
    [1, 1, 1, 1, 1, 1, 1, 1]
])

y_totals = np.array([float(g.sum()) for g in cell_groups])
contrasts = X.T @ y_totals

effects       = contrasts / (4.0 * r)
effects[0]    = contrasts[0] / (8.0 * r)
ss            = (contrasts**2) / (8.0 * r)

all_y          = exp_df['GPA_Delta'].values
ss_total       = float(np.sum((all_y - all_y.mean())**2))
ss_treatments  = float(np.sum(ss[1:]))
ss_error       = float(np.sum([np.sum((g - g.mean())**2) for g in cell_groups]))

df_treat  = 7
df_error  = 8 * (r - 1)   # 8*69 = 552
df_total  = 8 * r - 1     # 559

ms_treat   = ss_treatments / df_treat
ms_error   = ss_error / df_error
f_model    = ms_treat / ms_error
p_model    = float(1.0 - stats.f.cdf(f_model, df_treat, df_error))

f_stats  = (ss[1:] / 1.0) / ms_error
p_values = [float(1.0 - stats.f.cdf(f, 1, df_error)) for f in f_stats]

se_effect        = float(np.sqrt(ms_error / (2.0 * r)))
t_crit           = float(stats.t.ppf(1.0 - 0.05/2, df_error))
f_crit           = float(stats.f.ppf(1.0 - 0.05, 1, df_error))
ci_effect_margin = t_crit * se_effect

residuals               = np.concatenate([g - g.mean() for g in cell_groups])
shapiro_stat, shapiro_p = stats.shapiro(residuals)
levene_stat,  levene_p  = stats.levene(*cell_groups)

r_squared     = (ss_treatments / ss_total) * 100.0
r_squared_adj = (1.0 - (ms_error / (ss_total / df_total))) * 100.0

effects_names = [
    'A (Estudo Tradicional)', 'B (Uso de GenAI)', 'AB (Estudo x GenAI)',
    'C (Ansiedade)', 'AC (Estudo x Ansiedade)', 'BC (GenAI x Ansiedade)',
    'ABC (Interação Tríplice)'
]

anova_rows = []
for idx, name in enumerate(effects_names):
    eff   = float(effects[idx+1])
    t_val = eff / se_effect
    anova_rows.append({
        'Fonte de Variação': name,
        'Contraste':              round(float(contrasts[idx+1]), 4),
        'Efeito Estimado':        round(eff, 4),
        'IC 95% Inferior':        round(eff - ci_effect_margin, 4),
        'IC 95% Superior':        round(eff + ci_effect_margin, 4),
        't Calculado':            round(float(t_val), 4),
        'Soma de Quadrados (SS)': round(float(ss[idx+1]), 6),
        'Graus de Liberdade (GL)':1,
        'Quadrado Médio (MS)':    round(float(ss[idx+1]), 6),
        'F Calculado':            round(float(f_stats[idx]), 4),
        'p-valor':                float(p_values[idx]),
        'Percentual da Variância (%)': round(float((ss[idx+1]/ss_total)*100), 2),
        'Significância (alpha=0.05)': 'Sim (p < 0.05)' if p_values[idx] < 0.05 else 'Não'
    })

df_anova = pd.DataFrame(anova_rows)

anova_summary = {
    'projeto': 'Classificação fatorial observacional 2^3; 70 observações por célula',
    'natureza_dados': 'observacional; fatores não atribuídos pelo pesquisador',
    'aleatorizacao_experimental': False,
    'ordem_execucao_experimental_registrada': False,
    'unidade_observacional': 'Student_ID',
    'populacao_stem_junior': int(N_pop),
    'limiares_medianas': {
        'A_Traditional_Study_Hours':     round(med_A, 4),
        'B_Weekly_GenAI_Hours':          round(med_B, 4),
        'C_Anxiety_Level_During_Exams':  round(med_C, 4)
    },
    'observations_per_cell': r,
    'N_total': n_total,
    'media_global_Y':    round(float(effects[0]), 4),
    'ss_total':          round(ss_total, 6),
    'ss_tratamentos':    round(ss_treatments, 6),
    'ms_tratamentos':    round(ms_treat, 6),
    'df_tratamentos':    df_treat,
    'f_modelo':          round(float(f_model), 4),
    'p_modelo':          p_model,
    'ss_erro':           round(ss_error, 6),
    'ms_erro':           round(ms_error, 6),
    'df_erro':           df_error,
    'df_total':          df_total,
    'se_efeito':         round(se_effect, 6),
    'ic95_margem_efeito':round(ci_effect_margin, 4),
    't_critico_alpha05': round(t_crit, 4),
    'f_critico_alpha05': round(f_crit, 4),
    'r_squared_percent':     round(r_squared, 2),
    'r_squared_adj_percent': round(r_squared_adj, 2),
    'diagnostico_pressupostos': {
        'shapiro_wilk_residuos_W': round(float(shapiro_stat), 4),
        'shapiro_wilk_p':          float(shapiro_p),
        'levene_homocedasticidade_F': round(float(levene_stat), 4),
        'levene_p':                float(levene_p)
    },
    'anova_table':       anova_rows,
    'treatments_table':  treatment_records
}

with open(os.path.join(OUTPUT_DIR, 'projeto_fatorial_2k_r70_resultados.json'), 'w', encoding='utf-8') as f:
    json.dump(anova_summary, f, indent=2, ensure_ascii=False)

df_anova.to_csv(os.path.join(OUTPUT_DIR, 'tabela_anova_projeto_fatorial_2k_r70.csv'), index=False)
df_treatments.to_csv(os.path.join(OUTPUT_DIR, 'tabela_tratamentos_projeto_fatorial_2k_r70.csv'), index=False)
exp_df.to_csv(os.path.join(OUTPUT_DIR, 'amostra_experimental_560_alunos.csv'), index=False)

print(f"[70 observações/célula] N={n_total} | MS_erro={ms_error:.6f} | SE={se_effect:.4f} | IC95%=±{ci_effect_margin:.4f} | R²={r_squared:.2f}% | F_modelo={f_model:.4f} (p={p_model:.2e})")

# ============================================================
# GRÁFICOS DO PROJETO FATORIAL r=70
# 64: Efeitos Principais (A, B, C) com IC 95%
# 65: Interação A x B
# 66: Interação B x C
# 67: Pareto dos Efeitos Padronizados
# 68: Boxplot + Strip das 70 Réplicas (N=560)
# 69: Comparativo r=30 vs r=50 vs r=70 — Efeitos com IC 95%
# ============================================================
print("Iniciando geração de gráficos do projeto fatorial r=70...")

def fmt_p(p):
    return "p < 0.001" if p < 0.001 else f"p = {p:.3f}"

# ── Gráfico 64: Efeitos Principais ───────────────────────────
fig, ax = plt.subplots(figsize=(10, 5.5))

n_per_level     = 4.0 * r   # 280 obs / nível
ci_main_margin  = t_crit * np.sqrt(ms_error / n_per_level)

means_main = {
    'A-': exp_df[exp_df['A']==-1]['GPA_Delta'].mean(),
    'A+': exp_df[exp_df['A']== 1]['GPA_Delta'].mean(),
    'B-': exp_df[exp_df['B']==-1]['GPA_Delta'].mean(),
    'B+': exp_df[exp_df['B']== 1]['GPA_Delta'].mean(),
    'C-': exp_df[exp_df['C']==-1]['GPA_Delta'].mean(),
    'C+': exp_df[exp_df['C']== 1]['GPA_Delta'].mean(),
}

ax.errorbar([1,2],[means_main['A-'],means_main['A+']], yerr=ci_main_margin,
            fmt='-o', lw=2.5, capsize=6, capthick=1.5, color='#2ca02c', ecolor='#2ca02c', ms=8,
            label=f"A: Estudo ({effects[1]:+.4f}, {fmt_p(p_values[0])})")
ax.errorbar([3,4],[means_main['B-'],means_main['B+']], yerr=ci_main_margin,
            fmt='-s', lw=2.5, capsize=6, capthick=1.5, color='#1f77b4', ecolor='#1f77b4', ms=8,
            label=f"B: GenAI  ({effects[2]:+.4f}, {fmt_p(p_values[1])})")
ax.errorbar([5,6],[means_main['C-'],means_main['C+']], yerr=ci_main_margin,
            fmt='-^', lw=2.5, capsize=6, capthick=1.5, color='#d62728', ecolor='#d62728', ms=8,
            label=f"C: Ansied. ({effects[4]:+.4f}, {fmt_p(p_values[3])})")

ax.axhline(effects[0], color='black', ls='--', lw=1.2, label=f'Média Global $\\bar{{Y}}={effects[0]:.4f}$')
ax.set_title('64. Efeitos Principais – IC 95% ($r=70$, $N=560$)', fontsize=13, weight='bold', pad=15)
ax.set_ylabel(f'$\\Delta$GPA Médio com IC 95% (±{ci_main_margin:.3f})')
ax.set_xticks([1,2,3,4,5,6])
ax.set_xticklabels(['A(−)','A(+)','B(−)','B(+)','C(−)','C(+)'])

ci_leg = mlines.Line2D([],[],color='black',marker='|',ls='None',ms=9,
                        label=f'IC 95% (±{ci_main_margin:.4f}, $t_{{crit}}={t_crit:.3f}$)')
h, _ = ax.get_legend_handles_labels()
h.append(ci_leg)
ax.legend(handles=h, title='Fatores', bbox_to_anchor=(1.03,1), loc='upper left', frameon=True)
plt.savefig(os.path.join(IMG_DIR,'64_fatorial_r70_efeitos_principais.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("  Gerado: 64_fatorial_r70_efeitos_principais.png")

# ── Gráfico 65: Interação A x B ──────────────────────────────
fig, ax = plt.subplots(figsize=(10, 5.5))
ab_grid = exp_df.groupby(['A','B'])['GPA_Delta'].mean().unstack()

n_per_inter     = 2.0 * r   # 140 obs / ponto
ci_inter_margin = t_crit * np.sqrt(ms_error / n_per_inter)
x1, x2 = [0.95, 1.95], [1.05, 2.05]

ax.errorbar(x1,[ab_grid.loc[-1,-1],ab_grid.loc[1,-1]], yerr=ci_inter_margin,
            fmt='-o', lw=2.5, capsize=6, capthick=1.5, color='#1f77b4', ecolor='#1f77b4', ms=8,
            label=f'B(−) GenAI < {med_B:.2f}h')
ax.errorbar(x2,[ab_grid.loc[-1, 1],ab_grid.loc[1, 1]], yerr=ci_inter_margin,
            fmt='--s', lw=2.5, capsize=6, capthick=1.5, color='#ff7f0e', ecolor='#ff7f0e', ms=8,
            label=f'B(+) GenAI ≥ {med_B:.2f}h')

ax.set_title(f'65. Interação A×B – IC 95% ($r=70$, Efeito AB={effects[3]:+.4f}, {fmt_p(p_values[2])})', fontsize=12.5, weight='bold', pad=15)
ax.set_ylabel(f'$\\Delta$GPA Médio com IC 95% (±{ci_inter_margin:.3f})')
ax.set_xticks([1,2])
ax.set_xticklabels([f'A(−) Estudo < {med_A:.2f}h', f'A(+) Estudo ≥ {med_A:.2f}h'])
ax.set_xlim(0.7, 2.3)

ci_leg_i = mlines.Line2D([],[],color='black',marker='|',ls='None',ms=9,
                          label=f'IC 95% (±{ci_inter_margin:.4f}, n=140/ponto)')
h65, _ = ax.get_legend_handles_labels()
h65.append(ci_leg_i)
ax.legend(handles=h65, title='Nível B (GenAI)', bbox_to_anchor=(1.03,1), loc='upper left', frameon=True)
plt.savefig(os.path.join(IMG_DIR,'65_fatorial_r70_interacao_a_vs_b.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("  Gerado: 65_fatorial_r70_interacao_a_vs_b.png")

# ── Gráfico 66: Interação B x C ──────────────────────────────
fig, ax = plt.subplots(figsize=(10, 5.5))
bc_grid = exp_df.groupby(['B','C'])['GPA_Delta'].mean().unstack()

ax.errorbar(x1,[bc_grid.loc[-1,-1],bc_grid.loc[1,-1]], yerr=ci_inter_margin,
            fmt='-o', lw=2.5, capsize=6, capthick=1.5, color='#2ca02c', ecolor='#2ca02c', ms=8,
            label=f'C(−) Ansiedade < {med_C:.1f}')
ax.errorbar(x2,[bc_grid.loc[-1, 1],bc_grid.loc[1, 1]], yerr=ci_inter_margin,
            fmt='--^', lw=2.5, capsize=6, capthick=1.5, color='#d62728', ecolor='#d62728', ms=8,
            label=f'C(+) Ansiedade ≥ {med_C:.1f}')

ax.set_title(f'66. Interação B×C – IC 95% ($r=70$, Efeito BC={effects[6]:+.4f}, {fmt_p(p_values[5])})', fontsize=12.5, weight='bold', pad=15)
ax.set_ylabel(f'$\\Delta$GPA Médio com IC 95% (±{ci_inter_margin:.3f})')
ax.set_xticks([1,2])
ax.set_xticklabels([f'B(−) GenAI < {med_B:.2f}h', f'B(+) GenAI ≥ {med_B:.2f}h'])
ax.set_xlim(0.7, 2.3)

h66, _ = ax.get_legend_handles_labels()
h66.append(ci_leg_i)
ax.legend(handles=h66, title='Nível C (Ansiedade)', bbox_to_anchor=(1.03,1), loc='upper left', frameon=True)
plt.savefig(os.path.join(IMG_DIR,'66_fatorial_r70_interacao_b_vs_c.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("  Gerado: 66_fatorial_r70_interacao_b_vs_c.png")

# ── Gráfico 67: Pareto dos Efeitos Padronizados ───────────────
fig, ax = plt.subplots(figsize=(10, 5.5))
t_effects = np.abs(effects[1:]) / se_effect

pareto_df = pd.DataFrame({
    'Efeito': effects_names,
    't_calc': t_effects,
    'sig':    [p < 0.05 for p in p_values]
}).sort_values('t_calc', ascending=True)

bar_colors = ['#2171b5' if s else '#9ecae1' for s in pareto_df['sig']]
ax.barh(pareto_df['Efeito'], pareto_df['t_calc'], color=bar_colors, edgecolor='black', height=0.6)
ax.axvline(t_crit, color='#cb181d', ls='--', lw=2, label=f'$t_{{0.025,{df_error}}}={t_crit:.3f}$')

for bar in ax.patches:
    w = bar.get_width()
    ax.text(w+0.15, bar.get_y()+bar.get_height()/2, f'{w:.2f}', va='center', fontsize=9.5, weight='bold')

ax.set_xlim(0, max(pareto_df['t_calc'].max(), t_crit)*1.15)
ax.set_title('67. Pareto dos Efeitos Padronizados ($|t_{calc}|$, $r=70$)', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Estatística $|t|$ Padronizada')

sig_p   = mpatches.Patch(color='#2171b5', label='Significativo (p < 0.05)')
nsig_p  = mpatches.Patch(color='#9ecae1', label='Não Significativo')
h67, _  = ax.get_legend_handles_labels()
h67.extend([sig_p, nsig_p])
ax.legend(handles=h67, title='Critério', bbox_to_anchor=(1.03,1), loc='upper left', frameon=True)
plt.savefig(os.path.join(IMG_DIR,'67_fatorial_r70_pareto_efeitos.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("  Gerado: 67_fatorial_r70_pareto_efeitos.png")

# ── Gráfico 68: Boxplot + Strip das 70 Réplicas ──────────────
fig, ax = plt.subplots(figsize=(12, 6))
exp_df['Trat'] = ('A('+exp_df['A'].map({1:'+', -1:'-'})+') B('+
                  exp_df['B'].map({1:'+', -1:'-'})+') C('+
                  exp_df['C'].map({1:'+', -1:'-'})+')')
order_names = ['A(-) B(-) C(-)','A(+) B(-) C(-)','A(-) B(+) C(-)','A(+) B(+) C(-)',
               'A(-) B(-) C(+)','A(+) B(-) C(+)','A(-) B(+) C(+)','A(+) B(+) C(+)']

palette_treats = ['#e41a1c' if 'A(-)' in nm else '#377eb8' for nm in order_names]
sns.boxplot(data=exp_df, x='Trat', y='GPA_Delta', order=order_names,
            hue='Trat', palette=palette_treats, legend=False,
            ax=ax, width=0.55, showmeans=True,
            meanprops={"marker":"D","markerfacecolor":"yellow","markeredgecolor":"black","markersize":"8"})
sns.stripplot(data=exp_df, x='Trat', y='GPA_Delta', order=order_names,
              color='black', alpha=0.35, jitter=0.22, size=3.5, ax=ax)

ax.axhline(0, color='gray', ls='--', lw=1)
ax.set_title('68. Desempenho das 70 Réplicas nos 8 Tratamentos ($N=560$)', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Tratamento Fatorial')
ax.set_ylabel('$\\Delta$GPA (Y)')
ax.tick_params(axis='x', rotation=25)

p_min  = mpatches.Patch(color='#e41a1c', label='A(−) Estudo Baixo')
p_pls  = mpatches.Patch(color='#377eb8', label='A(+) Estudo Alto')
m_mean = mlines.Line2D([],[],color='yellow',marker='D',markeredgecolor='black',ls='None',ms=8, label='Média (r=70)')
m_rep  = mlines.Line2D([],[],color='black',marker='o',ls='None',ms=4,alpha=0.5, label='Réplica individual')

ax.legend(handles=[p_min,p_pls,m_mean,m_rep], title='Componentes',
          bbox_to_anchor=(1.03,1), loc='upper left', frameon=True)
plt.savefig(os.path.join(IMG_DIR,'68_fatorial_r70_dispersao_replicas_8_tratamentos.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("  Gerado: 68_fatorial_r70_dispersao_replicas_8_tratamentos.png")

# ── Gráfico 69: Comparativo r=30 vs r=50 vs r=70 ─────────────
r30_path = os.path.join(OUTPUT_DIR,'projeto_fatorial_2k_r30_resultados.json')
r50_path = os.path.join(OUTPUT_DIR,'projeto_fatorial_2k_r50_resultados.json')

if os.path.exists(r30_path) and os.path.exists(r50_path):
    with open(r30_path) as f: r30_data = json.load(f)
    with open(r50_path) as f: r50_data = json.load(f)

    fig, ax = plt.subplots(figsize=(11.5, 6.5))
    y_idx = np.arange(len(effects_names))[::-1]

    eff_r30 = [row['Efeito Estimado'] for row in r30_data['anova_table']]
    eff_r50 = [row['Efeito Estimado'] for row in r50_data['anova_table']]
    eff_r70 = [row['Efeito Estimado'] for row in anova_rows]

    ci30 = r30_data['ic95_margem_efeito']
    ci50 = r50_data['ic95_margem_efeito']
    ci70 = ci_effect_margin

    ax.errorbar(eff_r30, y_idx+0.22, xerr=ci30, fmt='o', color='#7f7f7f', ecolor='#7f7f7f',
                capsize=5, ms=7, lw=1.8, label=f'r=30, N=240 (IC ±{ci30:.4f})')
    ax.errorbar(eff_r50, y_idx+0.00, xerr=ci50, fmt='s', color='#1f77b4', ecolor='#1f77b4',
                capsize=5, ms=7, lw=1.8, label=f'r=50, N=400 (IC ±{ci50:.4f})')
    ax.errorbar(eff_r70, y_idx-0.22, xerr=ci70, fmt='^', color='#2ca02c', ecolor='#2ca02c',
                capsize=5, ms=7, lw=1.8, label=f'r=70, N=560 (IC ±{ci70:.4f})')

    ax.axvline(0, color='#cb181d', ls='--', lw=1.5, label='Efeito Nulo (0.000)')
    ax.set_yticks(y_idx)
    ax.set_yticklabels(effects_names, fontsize=10)
    ax.set_xlabel('Efeito Estimado no $\\Delta$GPA – IC 95%', fontsize=11)
    ax.set_title('69. Comparativo Histórico: Efeitos e Precisão ($r=30$ vs $r=50$ vs $r=70$)', fontsize=13, weight='bold', pad=15)
    ax.legend(title='Rodada Experimental', bbox_to_anchor=(1.03,1), loc='upper left', frameon=True)

    plt.savefig(os.path.join(IMG_DIR,'69_comparativo_r30_r50_r70_efeitos_ic95.png'), dpi=300, bbox_inches='tight')
    plt.close(fig)
    print("  Gerado: 69_comparativo_r30_r50_r70_efeitos_ic95.png")

print("Todos os gráficos do projeto fatorial 2^3 x 70 foram gerados com sucesso.")
