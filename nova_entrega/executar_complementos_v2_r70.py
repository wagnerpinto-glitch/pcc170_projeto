"""
Script: Complementos para Apresentação v2 (r = 70, N = 560)
1. Gráfico 85: Interação A x C (Estudo Tradicional x Ansiedade) com IC 95%
2. Teste de Estabilidade Multi-Semente (10 sementes aleatórias independentes com r = 70)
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

# ── 1. Gráfico 85: Interação A x C na amostra r = 70 (N = 560) ───────────────
exp_df = pd.read_csv(os.path.join(OUTPUT_DIR, 'amostra_experimental_560_alunos.csv'))
with open(os.path.join(OUTPUT_DIR, 'projeto_fatorial_2k_r70_resultados.json')) as f:
    r70 = json.load(f)

r = 70
ms_error = r70['ms_erro']
t_crit = r70['t_critico_alpha05']
ci_inter_margin = t_crit * np.sqrt(ms_error / (2.0 * r))
med_A = r70['limiares_medianas']['A_Traditional_Study_Hours']
med_C = r70['limiares_medianas']['C_Anxiety_Level_During_Exams']

ac_row = [row for row in r70['anova_table'] if row['Fonte de Variação'].startswith('AC')][0]
eff_ac = ac_row['Efeito Estimado']
p_ac = ac_row['p-valor']

ac_grid = exp_df.groupby(['A', 'C'])['GPA_Delta'].mean().unstack()
x1, x2 = [0.95, 1.95], [1.05, 2.05]

fig, ax = plt.subplots(figsize=(10, 5.5))
ax.errorbar(x1, [ac_grid.loc[-1, -1], ac_grid.loc[1, -1]], yerr=ci_inter_margin,
            fmt='-o', lw=2.5, capsize=6, capthick=1.5, color='#2ca02c', ecolor='#2ca02c', ms=8,
            label=f'Ansiedade Baixa C(−) (< {med_C:.1f})')
ax.errorbar(x2, [ac_grid.loc[-1, 1], ac_grid.loc[1, 1]], yerr=ci_inter_margin,
            fmt='--^', lw=2.5, capsize=6, capthick=1.5, color='#d62728', ecolor='#d62728', ms=8,
            label=f'Ansiedade Alta C(+) (≥ {med_C:.1f})')

ax.set_title(f'85. Interação Significativa A×C com IC 95% ($r=70$, Efeito AC={eff_ac:+.4f}, p={p_ac:.4f})',
             fontsize=12.5, weight='bold', pad=15)
ax.set_ylabel(f'$\\Delta$GPA Médio com IC 95% (±{ci_inter_margin:.3f})')
ax.set_xticks([1, 2])
ax.set_xticklabels([f'Estudo Baixo A(−)\n(< {med_A:.2f}h)', f'Estudo Alto A(+)\n(≥ {med_A:.2f}h)'])
ax.set_xlim(0.7, 2.3)

ci_leg = mlines.Line2D([], [], color='black', marker='|', ls='None', ms=9,
                       label=f'IC 95% (±{ci_inter_margin:.4f}, n=140/ponto)')
h, _ = ax.get_legend_handles_labels()
h.append(ci_leg)
ax.legend(handles=h, title='Nível de Ansiedade (Fator C)', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)
plt.savefig(os.path.join(IMG_DIR, '85_fatorial_r70_interacao_a_vs_c.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 85_fatorial_r70_interacao_a_vs_c.png")

# ── 2. Estabilidade Multi-Semente (10 sementes independentes, r = 70) ────────
df_full = pd.read_csv(CSV_PATH)
df_full['GPA_Delta'] = df_full['Post_Semester_GPA'] - df_full['Pre_Semester_GPA']
sub = df_full[(df_full['Major_Category'] == 'STEM') & (df_full['Year_of_Study'] == 'Junior')].copy()
sub['A'] = np.where(sub['Traditional_Study_Hours'] >= sub['Traditional_Study_Hours'].median(), 1, -1)
sub['B'] = np.where(sub['Weekly_GenAI_Hours'] >= sub['Weekly_GenAI_Hours'].median(), 1, -1)
sub['C'] = np.where(sub['Anxiety_Level_During_Exams'] >= sub['Anxiety_Level_During_Exams'].median(), 1, -1)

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
yates_tuples = [(-1,-1,-1),(1,-1,-1),(-1,1,-1),(1,1,-1),(-1,-1,1),(1,-1,1),(-1,1,1),(1,1,1)]
names = ['A', 'B', 'AB', 'C', 'AC', 'BC', 'ABC']

seeds = [123, 456, 789, 101, 202, 303, 404, 505, 606, 707]
eff_matrix = np.zeros((len(seeds), 7))
sig_matrix = np.zeros((len(seeds), 7), dtype=bool)

for si, sd in enumerate(seeds):
    cells = [grp.sample(n=r, random_state=sd)['GPA_Delta'].values for _, grp in sub.groupby(['A', 'B', 'C'])]
    # Garantir ordem de Yates
    sdf = pd.concat([grp.sample(n=r, random_state=sd) for _, grp in sub.groupby(['A', 'B', 'C'])])
    groups_y = [sdf[(sdf['A']==a)&(sdf['B']==b)&(sdf['C']==c)]['GPA_Delta'].values for a, b, c in yates_tuples]
    y_tot = np.array([g.sum() for g in groups_y])
    contr = X.T @ y_tot
    effs = contr[1:] / (4.0 * r)
    ss = (contr[1:] ** 2) / (8.0 * r)
    sse = sum(np.sum((g - g.mean())**2) for g in groups_y)
    mse = sse / (8 * (r - 1))
    f_vals = ss / mse
    p_vals = [1.0 - stats.f.cdf(fv, 1, 8*(r-1)) for fv in f_vals]
    eff_matrix[si] = effs
    sig_matrix[si] = [pv < 0.05 for pv in p_vals]

seed_summary = {}
print("\n=== ESTABILIDADE MULTI-SEMENTE (10 SEMENTES, r = 70) ===")
for i, nm in enumerate(names):
    seed_summary[nm] = {
        'media_efeito': round(float(eff_matrix[:, i].mean()), 4),
        'dp_entre_sementes': round(float(eff_matrix[:, i].std(ddof=1)), 4),
        'sig_count': int(sig_matrix[:, i].sum()),
        'n_seeds': len(seeds)
    }
    print(f"  {nm:4s} | média={seed_summary[nm]['media_efeito']:+.4f} | DP_sementes={seed_summary[nm]['dp_entre_sementes']:.4f} | Sig={seed_summary[nm]['sig_count']}/10")

with open(os.path.join(OUTPUT_DIR, 'estabilidade_sementes_r70.json'), 'w', encoding='utf-8') as f:
    json.dump(seed_summary, f, indent=2, ensure_ascii=False)
