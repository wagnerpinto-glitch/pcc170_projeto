"""
Script: Gera todas as figuras exclusivas para o Relatório Final (Relatorio_Latex/figuras/)
Regra:
  - Figura 71 (71_bootstrap_distribuicoes_7_efeitos.png): copiada com legenda AO LADO.
  - Demais figuras usadas no relatório: geradas com legenda ABAIXO do gráfico
    (bbox_to_anchor=(0.5, -0.18), loc='upper center'), preservando intactas as
    figuras originais em /home/wagner/pcc170/nova_entrega/figures/ usadas na apresentação.
"""

import os
import json
import shutil
import numpy as np
import pandas as pd
import scipy.stats as stats
import statsmodels.formula.api as smf
import matplotlib.pyplot as plt
import matplotlib.lines as mlines
import matplotlib.patches as mpatches
import seaborn as sns

os.environ['MPLCONFIGDIR'] = '/tmp/mplconfig'
os.makedirs('/tmp/mplconfig', exist_ok=True)
sns.set_theme(style='whitegrid', font_scale=1.05)

ROOT_DIR = '/home/wagner/pcc170/nova_entrega'
ORIG_IMG = os.path.join(ROOT_DIR, 'figures')
REL_IMG  = os.path.join(ROOT_DIR, 'docs', 'Relatorio_Latex', 'figuras')
os.makedirs(REL_IMG, exist_ok=True)

CSV_FULL = '/home/wagner/pcc170/csv/ai_student_impact_dataset.csv'

def save_rel(fig, fname):
    plt.savefig(os.path.join(REL_IMG, fname), dpi=300, bbox_inches='tight')
    plt.close(fig)
    print(f"  [Relatório] Gerado: {fname}")

def fmt_p(p):
    return "p < 0.001" if p < 0.001 else f"p = {p:.3f}"

# ── Copiar Figura 71 (legenda ao lado) ───────────────────────────────────────
shutil.copy2(
    os.path.join(ORIG_IMG, '71_bootstrap_distribuicoes_7_efeitos.png'),
    os.path.join(REL_IMG, '71_bootstrap_distribuicoes_7_efeitos.png')
)
print("  [Relatório] Copiado (legenda ao lado): 71_bootstrap_distribuicoes_7_efeitos.png")

# ── Carregar bases e JSONs já calculados ─────────────────────────────────────
df_full = pd.read_csv(CSV_FULL)
df_full['GPA_Delta'] = df_full['Post_Semester_GPA'] - df_full['Pre_Semester_GPA']
sub = df_full[(df_full['Major_Category'] == 'STEM') & (df_full['Year_of_Study'] == 'Junior')].copy()

exp_df = pd.read_csv(os.path.join(ROOT_DIR, 'amostra_experimental_560_alunos.csv'))
with open(os.path.join(ROOT_DIR, 'projeto_fatorial_2k_r30_resultados.json')) as f: r30 = json.load(f)
with open(os.path.join(ROOT_DIR, 'projeto_fatorial_2k_r50_resultados.json')) as f: r50 = json.load(f)
with open(os.path.join(ROOT_DIR, 'projeto_fatorial_2k_r70_resultados.json')) as f: r70 = json.load(f)
with open(os.path.join(ROOT_DIR, 'bootstrap_r70_resultados.json')) as f: boot_r70 = json.load(f)
with open(os.path.join(ROOT_DIR, 'anova_kruskal_posthoc_bootstrap_r70.json')) as f: posthoc_r70 = json.load(f)
with open(os.path.join(ROOT_DIR, 'alocacao_variacao_r70_bootstrap.json')) as f: alloc_r70 = json.load(f)
with open(os.path.join(ROOT_DIR, 'ancova_e_rsm_r70_resultados.json')) as f: ancova_rsm = json.load(f)

med_A = r70['limiares_medianas']['A_Traditional_Study_Hours']
med_B = r70['limiares_medianas']['B_Weekly_GenAI_Hours']
med_C = r70['limiares_medianas']['C_Anxiety_Level_During_Exams']

# ── 1) AED: 21, 22, 23, 24 (legenda abaixo) ─────────────────────────────────
def plot_aed_pdf(series, title, xlabel, ylabel, fname, colors, x_range,
                 bins, normal_label, cutoff=None, discrete=False):
    fig, ax = plt.subplots(figsize=(9.5, 5.5))
    x = np.linspace(*x_range, 500)
    hist_args = {'discrete': True} if discrete else {'bins': bins}
    sns.histplot(series, stat='density', color=colors[0], alpha=0.35, ax=ax,
                 label='Histograma Amostral (Densidade)', **hist_args)
    ax.plot(x, stats.gaussian_kde(series)(x), color=colors[1], linewidth=2.5,
            label='PDF Estimada Não-Paramétrica (KDE)')
    ax.plot(x, stats.norm.pdf(x, loc=series.mean(), scale=series.std()),
            color=colors[2], linewidth=2, linestyle='--', label=normal_label)
    if cutoff is None:
        ax.axvline(series.mean(), color=colors[2], linestyle=':', label=f'Média ({series.mean():.3f})')
        ax.axvline(series.median(), color=colors[1], linestyle='-.', label=f'Mediana ({series.median():.3f})')
    else:
        value, label = cutoff
        ax.axvline(value, color='black', linewidth=1.5, label=label)
    if discrete:
        ax.set_xticks(range(1, 11))
    ax.set_title(title, fontsize=13, weight='bold', pad=15)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.legend(bbox_to_anchor=(0.5, -0.17), loc='upper center', ncol=2, frameon=True)
    save_rel(fig, fname)

y = sub['GPA_Delta']
a = sub['Traditional_Study_Hours']
b = sub['Weekly_GenAI_Hours']
c = sub['Anxiety_Level_During_Exams']
plot_aed_pdf(y, '21. Função de Densidade de Probabilidade (PDF): Delta GPA (Variável Y)',
             'Delta GPA (Pós - Pré)', 'Densidade de Probabilidade $f(y)$',
             '21_pdf_resposta_delta_gpa.png', ('#2ca02c', '#1b7837', '#762a83'),
             (y.min() - 0.2, y.max() + 0.2), 40,
             f'PDF Teórica Normal (μ={y.mean():.3f}, σ={y.std():.3f})')
plot_aed_pdf(a, '22. Função de Densidade (PDF): Horas de Estudo Tradicional (Fator A)',
             'Horas Semanais de Estudo Tradicional', 'Densidade de Probabilidade $f(a)$',
             '22_pdf_fator_a_estudo_tradicional.png', ('#1f77b4', '#08519c', '#cb181d'),
             (0, a.max() + 5), 35, f'PDF Normal (μ={a.mean():.2f}h, σ={a.std():.2f}h)',
             (med_A, f'Corte Fatorial (Mediana = {med_A:.2f}h)'))
plot_aed_pdf(b, '23. Função de Densidade (PDF): Uso Semanal de GenAI (Fator B)',
             'Horas Semanais de GenAI', 'Densidade de Probabilidade $f(b)$',
             '23_pdf_fator_b_genai_horas.png', ('#ff7f0e', '#d95f02', '#7570b3'),
             (0, b.max() + 2), 40, f'PDF Normal (μ={b.mean():.2f}h, σ={b.std():.2f}h)',
             (med_B, f'Corte Fatorial (Mediana = {med_B:.2f}h)'))
plot_aed_pdf(c, '24. Função de Densidade (PDF): Nível de Ansiedade em Exames (Fator C)',
             'Nível de Ansiedade (Escala 1 a 10)', 'Densidade de Probabilidade $f(c)$',
             '24_pdf_fator_c_ansiedade.png', ('#d62728', '#99000d', '#02818a'),
             (1, 10), 10, f'Ajuste Normal (μ={c.mean():.2f}, σ={c.std():.2f})',
             (med_C, f'Corte Fatorial (Mediana = {med_C:.1f})'), discrete=True)

# ── 2) 69: Comparativo r=30 vs r=50 vs r=70 (legenda abaixo) ────────────────
effects_names = [row['Fonte de Variação'] for row in r70['anova_table']]
fig, ax = plt.subplots(figsize=(10.5, 5.8))
y_idx = np.arange(len(effects_names))[::-1]
ax.errorbar([r_i['Efeito Estimado'] for r_i in r30['anova_table']], y_idx + 0.22, xerr=r30['ic95_margem_efeito'],
            fmt='o', color='#7f7f7f', ecolor='#7f7f7f', capsize=4.5, ms=6.5, lw=1.8,
            label=f"r=30, N=240 (IC ±{r30['ic95_margem_efeito']:.4f})")
ax.errorbar([r_i['Efeito Estimado'] for r_i in r50['anova_table']], y_idx, xerr=r50['ic95_margem_efeito'],
            fmt='s', color='#1f77b4', ecolor='#1f77b4', capsize=4.5, ms=6.5, lw=1.8,
            label=f"r=50, N=400 (IC ±{r50['ic95_margem_efeito']:.4f})")
ax.errorbar([r_i['Efeito Estimado'] for r_i in r70['anova_table']], y_idx - 0.22, xerr=r70['ic95_margem_efeito'],
            fmt='^', color='#2ca02c', ecolor='#2ca02c', capsize=4.5, ms=6.5, lw=1.8,
            label=f"r=70, N=560 (IC ±{r70['ic95_margem_efeito']:.4f})")
ax.axvline(0, color='#cb181d', ls='--', lw=1.4, label='Efeito Nulo (0)')
ax.set_yticks(y_idx)
ax.set_yticklabels(effects_names, fontsize=9.5)
ax.set_xlabel('Efeito Estimado no $\\Delta$GPA – IC 95%', fontsize=10.5)
ax.set_title('69. Comparativo Histórico: Efeitos e Precisão ($r=30$ vs $r=50$ vs $r=70$)', fontsize=12.5, weight='bold', pad=12)
ax.legend(bbox_to_anchor=(0.5, -0.15), loc='upper center', ncol=2, frameon=True)
save_rel(fig, '69_comparativo_r30_r50_r70_efeitos_ic95.png')

# ── 3) 64: Efeitos Principais r=70 (legenda abaixo) ──────────────────────────
r = 70
ms_error = r70['ms_erro']
t_crit = r70['t_critico_alpha05']
ci_main = t_crit * np.sqrt(ms_error / (4.0 * r))
fig, ax = plt.subplots(figsize=(9.5, 5.2))
mA0, mA1 = exp_df[exp_df['A']==-1]['GPA_Delta'].mean(), exp_df[exp_df['A']==1]['GPA_Delta'].mean()
mB0, mB1 = exp_df[exp_df['B']==-1]['GPA_Delta'].mean(), exp_df[exp_df['B']==1]['GPA_Delta'].mean()
mC0, mC1 = exp_df[exp_df['C']==-1]['GPA_Delta'].mean(), exp_df[exp_df['C']==1]['GPA_Delta'].mean()
ax.errorbar([1,2], [mA0, mA1], yerr=ci_main, fmt='-o', lw=2.5, capsize=6, color='#2ca02c', ms=8,
            label=f"A: Estudo ({r70['anova_table'][0]['Efeito Estimado']:+.4f}, {fmt_p(r70['anova_table'][0]['p-valor'])})")
ax.errorbar([3,4], [mB0, mB1], yerr=ci_main, fmt='-s', lw=2.5, capsize=6, color='#1f77b4', ms=8,
            label=f"B: GenAI ({r70['anova_table'][1]['Efeito Estimado']:+.4f}, {fmt_p(r70['anova_table'][1]['p-valor'])})")
ax.errorbar([5,6], [mC0, mC1], yerr=ci_main, fmt='-^', lw=2.5, capsize=6, color='#d62728', ms=8,
            label=f"C: Ansiedade ({r70['anova_table'][3]['Efeito Estimado']:+.4f}, {fmt_p(r70['anova_table'][3]['p-valor'])})")
ax.axhline(r70['media_global_Y'], color='black', ls='--', lw=1.2, label=f"Média Global $\\bar{{Y}}={r70['media_global_Y']:.4f}$")
ax.set_xticks([1,2,3,4,5,6])
ax.set_xticklabels(['A(−)', 'A(+)', 'B(−)', 'B(+)', 'C(−)', 'C(+)'])
ax.set_ylabel(f'$\\Delta$GPA Médio com IC 95% (±{ci_main:.3f})')
ax.set_title('64. Efeitos Principais – IC 95% ($r=70$, $N=560$)', fontsize=12.5, weight='bold', pad=12)
ax.legend(bbox_to_anchor=(0.5, -0.15), loc='upper center', ncol=2, frameon=True)
save_rel(fig, '64_fatorial_r70_efeitos_principais.png')

# ── 4) 67: Pareto r=70 (legenda abaixo) ──────────────────────────────────────
fig, ax = plt.subplots(figsize=(9.5, 5.2))
pareto_df = pd.DataFrame({
    'Efeito': effects_names,
    't_calc': [abs(row['t Calculado']) for row in r70['anova_table']],
    'sig': [row['p-valor'] < 0.05 for row in r70['anova_table']]
}).sort_values('t_calc', ascending=True)
bar_cols = ['#2171b5' if s else '#9ecae1' for s in pareto_df['sig']]
ax.barh(pareto_df['Efeito'], pareto_df['t_calc'], color=bar_cols, edgecolor='black', height=0.6)
ax.axvline(t_crit, color='#cb181d', ls='--', lw=2, label=f'$t_{{0.025, 552}} = {t_crit:.3f}$ ($\\alpha=0.05$)')
for bar in ax.patches:
    w = bar.get_width()
    ax.text(w + 0.14, bar.get_y() + bar.get_height()/2, f'{w:.2f}', va='center', fontsize=9, weight='bold')
ax.set_xlim(0, pareto_df['t_calc'].max() * 1.14)
ax.set_xlabel('Estatística $|t|$ Padronizada')
ax.set_title('67. Pareto dos Efeitos Padronizados ($|t_{calc}|$, $r=70$)', fontsize=12.5, weight='bold', pad=12)
h67, _ = ax.get_legend_handles_labels()
h67.extend([mpatches.Patch(color='#2171b5', label='Significativo (p < 0.05)'),
            mpatches.Patch(color='#9ecae1', label='Não Significativo')])
ax.legend(handles=h67, bbox_to_anchor=(0.5, -0.16), loc='upper center', ncol=3, frameon=True)
save_rel(fig, '67_fatorial_r70_pareto_efeitos.png')

# ── 5) 85: Interação A x C (legenda abaixo) ──────────────────────────────────
ci_inter = t_crit * np.sqrt(ms_error / (2.0 * r))
ac_grid = exp_df.groupby(['A', 'C'])['GPA_Delta'].mean().unstack()
ac_row = r70['anova_table'][4]
fig, ax = plt.subplots(figsize=(9.2, 5.2))
ax.errorbar([0.95, 1.95], [ac_grid.loc[-1,-1], ac_grid.loc[1,-1]], yerr=ci_inter, fmt='-o', lw=2.5, capsize=6, color='#2ca02c', ms=8,
            label=f'Ansiedade Baixa C(−) (< {med_C:.1f})')
ax.errorbar([1.05, 2.05], [ac_grid.loc[-1, 1], ac_grid.loc[1, 1]], yerr=ci_inter, fmt='--^', lw=2.5, capsize=6, color='#d62728', ms=8,
            label=f'Ansiedade Alta C(+) (≥ {med_C:.1f})')
ax.set_xticks([1, 2])
ax.set_xticklabels([f'Estudo Baixo A(−) (< {med_A:.2f}h)', f'Estudo Alto A(+) (≥ {med_A:.2f}h)'])
ax.set_xlim(0.7, 2.3)
ax.set_ylabel(f'$\\Delta$GPA Médio com IC 95% (±{ci_inter:.3f})')
ax.set_title(f"85. Interação Significativa A×C ($r=70$, Efeito AC={ac_row['Efeito Estimado']:+.4f}, p={ac_row['p-valor']:.4f})",
             fontsize=12, weight='bold', pad=12)
ax.legend(bbox_to_anchor=(0.5, -0.15), loc='upper center', ncol=2, frameon=True)
save_rel(fig, '85_fatorial_r70_interacao_a_vs_c.png')

# ── 6) 68: Boxplot 70 Réplicas (legenda abaixo) ──────────────────────────────
fig, ax = plt.subplots(figsize=(10.5, 5.6))
exp_df['Trat'] = ('A('+exp_df['A'].map({1:'+', -1:'-'})+') B('+
                  exp_df['B'].map({1:'+', -1:'-'})+') C('+
                  exp_df['C'].map({1:'+', -1:'-'})+')')
order_names = ['A(-) B(-) C(-)','A(+) B(-) C(-)','A(-) B(+) C(-)','A(+) B(+) C(-)',
               'A(-) B(-) C(+)','A(+) B(-) C(+)','A(-) B(+) C(+)','A(+) B(+) C(+)']
pal = {nm: '#e41a1c' if 'A(-)' in nm else '#377eb8' for nm in order_names}
sns.boxplot(data=exp_df, x='Trat', y='GPA_Delta', order=order_names, hue='Trat', palette=pal, legend=False,
            ax=ax, width=0.55, showmeans=True, meanprops={"marker":"D","markerfacecolor":"yellow","markeredgecolor":"black","markersize":"7"})
sns.stripplot(data=exp_df, x='Trat', y='GPA_Delta', order=order_names, color='black', alpha=0.35, jitter=0.22, size=3.3, ax=ax)
ax.axhline(0, color='gray', ls='--', lw=1)
ax.set_title('68. Desempenho das 70 Réplicas nos 8 Tratamentos ($N=560$)', fontsize=12.5, weight='bold', pad=12)
ax.set_xlabel('Tratamento Fatorial')
ax.set_ylabel('$\\Delta$GPA (Y)')
ax.tick_params(axis='x', rotation=20)
ax.legend(handles=[
    mpatches.Patch(color='#e41a1c', label='A(−) Estudo Baixo'),
    mpatches.Patch(color='#377eb8', label='A(+) Estudo Alto'),
    mlines.Line2D([],[],color='yellow',marker='D',markeredgecolor='black',ls='None',ms=7,label='Média (r=70)'),
    mlines.Line2D([],[],color='black',marker='o',ls='None',ms=4,alpha=0.5,label='Réplica individual')
], bbox_to_anchor=(0.5, -0.24), loc='upper center', ncol=4, frameon=True)
save_rel(fig, '68_fatorial_r70_dispersao_replicas_8_tratamentos.png')

# ── 7) 70: Bootstrap vs Paramétrico IC 95% (legenda abaixo) ──────────────────
fig, ax = plt.subplots(figsize=(10.2, 5.6))
y_idx = np.arange(len(effects_names))[::-1]
p_eff = np.array([e['Efeito Param.'] for e in boot_r70['efeitos']])
p_lo  = np.array([e['IC 95% Param. Lo'] for e in boot_r70['efeitos']])
p_hi  = np.array([e['IC 95% Param. Hi'] for e in boot_r70['efeitos']])
b_eff = np.array([e['Média Boot.'] for e in boot_r70['efeitos']])
b_lo  = np.array([e['IC 95% Boot. Lo'] for e in boot_r70['efeitos']])
b_hi  = np.array([e['IC 95% Boot. Hi'] for e in boot_r70['efeitos']])
ax.errorbar(p_eff, y_idx+0.16, xerr=[p_eff-p_lo, p_hi-p_eff], fmt='o', color='#1f77b4', capsize=4.5, ms=6.5, lw=2,
            label='Paramétrico (ANOVA, IC ±0.0295)')
ax.errorbar(b_eff, y_idx-0.16, xerr=[b_eff-b_lo, b_hi-b_eff], fmt='s', color='#d62728', capsize=4.5, ms=6.5, lw=2,
            label='Bootstrap (B=5000, Percentil 2,5–97,5%)')
ax.axvline(0, color='black', ls='--', lw=1.3, label='Efeito Nulo (0)')
ax.set_yticks(y_idx)
ax.set_yticklabels(effects_names, fontsize=9.5)
ax.set_xlabel('Efeito Estimado no $\\Delta$GPA – IC 95%')
ax.set_title('70. Paramétrico vs Bootstrap ($B=5000$): Efeitos e IC 95% — $r=70$', fontsize=12.5, weight='bold', pad=12)
ax.legend(bbox_to_anchor=(0.5, -0.15), loc='upper center', ncol=3, frameon=True)
save_rel(fig, '70_bootstrap_vs_parametrico_ic95.png')

# ── 8) 75: Tukey HSD 28 pares (legenda abaixo) ───────────────────────────────
df_p = pd.DataFrame(posthoc_r70['pares_28']).sort_values('Diff_Medias', ascending=True).reset_index(drop=True)
fig, ax = plt.subplots(figsize=(10.2, 8.8))
for idx, row in df_p.iterrows():
    col = '#2171b5' if row['Tukey_Sig'] == 'Sim' else '#969696'
    ax.errorbar(row['Diff_Medias'], idx, xerr=[[row['Diff_Medias']-row['Tukey_IC95_Lo']],[row['Tukey_IC95_Hi']-row['Diff_Medias']]],
                fmt='o', color=col, ecolor=col, capsize=3, ms=5, lw=1.5)
ax.axvline(0, color='#cb181d', ls='--', lw=1.4, label='Diferença Nula (0)')
ax.set_yticks(np.arange(len(df_p)))
ax.set_yticklabels(df_p['Par'], fontsize=8.5)
ax.set_xlabel('Diferença de Médias no $\\Delta$GPA com IC 95% (Tukey HSD)')
ax.set_title('75. Pós-Hoc Paramétrico Tukey HSD: Todos os 28 Pares ($r=70, N=560$)', fontsize=12.5, weight='bold', pad=12)
h75, _ = ax.get_legend_handles_labels()
h75.extend([mpatches.Patch(color='#2171b5', label='Significativo (13 pares)'),
            mpatches.Patch(color='#969696', label='Não Significativo (15 pares)')])
ax.legend(handles=h75, bbox_to_anchor=(0.5, -0.09), loc='upper center', ncol=3, frameon=True)
save_rel(fig, '75_anova_tukey_hsd_28_pares.png')

# ── 9) 78: Médias, Medianas e CLD (legenda abaixo) ───────────────────────────
df_t = pd.DataFrame(posthoc_r70['tratamentos']).sort_values('Media', ascending=True).reset_index(drop=True)
fig, ax = plt.subplots(figsize=(10.2, 5.4))
y_t = np.arange(len(df_t))
ax.errorbar(df_t['Media'], y_t+0.14, xerr=[df_t['Media']-df_t['Media_Boot_IC95_Lo'], df_t['Media_Boot_IC95_Hi']-df_t['Media']],
            fmt='o', color='#1f77b4', capsize=4.5, ms=6.5, lw=1.8, label='Média + IC 95% Bootstrap ($B=5000$)')
ax.errorbar(df_t['Mediana'], y_t-0.14, xerr=[df_t['Mediana']-df_t['Mediana_Boot_IC95_Lo'], df_t['Mediana_Boot_IC95_Hi']-df_t['Mediana']],
            fmt='s', color='#2ca02c', capsize=4.5, ms=6, lw=1.8, label='Mediana + IC 95% Bootstrap ($B=5000$)')
for idx, row in df_t.iterrows():
    x_txt = max(row['Media_Boot_IC95_Hi'], row['Mediana_Boot_IC95_Hi']) + 0.008
    ax.text(x_txt, idx, f"Tukey: [{row['CLD_Tukey']}] | Dunn: [{row['CLD_Dunn_Holm']}]", va='center', fontsize=8.5, weight='bold')
ax.set_yticks(y_t)
ax.set_yticklabels(df_t['Tratamento'], fontsize=10, weight='bold')
ax.set_xlim(0.05, df_t['Media_Boot_IC95_Hi'].max() + 0.14)
ax.set_xlabel('$\\Delta$GPA Estimado com IC 95% Bootstrap ($B=5000$)')
ax.set_title('78. Médias, Medianas Bootstrap e Agrupamentos Pós-Hoc (CLD) — $r=70$', fontsize=12.5, weight='bold', pad=12)
ax.legend(bbox_to_anchor=(0.5, -0.15), loc='upper center', ncol=2, frameon=True)
save_rel(fig, '78_tratamentos_r70_medias_medianas_cld.png')

# ── 10) 79 & 80: Alocação SST e Bootstrap SSE (legenda abaixo) ───────────────
plot_rows = [x for x in alloc_r70['tabela_alocacao'] if x['Fonte_de_Variacao'] not in ('Modelo Global (Tratamentos)', 'Total Corrigido (SST)')]
df_p79 = pd.DataFrame(plot_rows).iloc[::-1].reset_index(drop=True)
fig, ax = plt.subplots(figsize=(10.5, 5.8))
y_79 = np.arange(len(df_p79))
ax.barh(y_79+0.16, df_p79['Alocacao_SST_Param_Pct'], height=0.32, color='#1f77b4', edgecolor='black', label='Paramétrico ($SS/SST$)')
ax.barh(y_79-0.16, df_p79['Alocacao_Boot_Media_Pct'], height=0.32, color='#ff7f0e', edgecolor='black', alpha=0.85,
        xerr=[df_p79['Alocacao_Boot_Media_Pct']-df_p79['Alocacao_Boot_IC95_Lo_Pct'], df_p79['Alocacao_Boot_IC95_Hi_Pct']-df_p79['Alocacao_Boot_Media_Pct']],
        capsize=4, label='Bootstrap ($B=5000$) Média + IC 95%')
for i, row in df_p79.iterrows():
    ax.text(max(row['Alocacao_SST_Param_Pct'], row['Alocacao_Boot_IC95_Hi_Pct'])+1.2, i,
            f"Param: {row['Alocacao_SST_Param_Pct']:.2f}% | Boot: {row['Alocacao_Boot_Media_Pct']:.2f}% [{row['Alocacao_Boot_IC95_Lo_Pct']:.1f}–{row['Alocacao_Boot_IC95_Hi_Pct']:.1f}%]",
            va='center', fontsize=8.3, weight='bold')
ax.set_yticks(y_79)
ax.set_yticklabels(df_p79['Fonte_de_Variacao'], fontsize=9.5)
ax.set_xlim(0, 124)
ax.set_xlabel('Alocação da Variação Total (% de $SST$)')
ax.set_title('79. Alocação da Variação ($SST$) e Erro Experimental ($SSE$) — $r=70$', fontsize=12.5, weight='bold', pad=12)
ax.legend(bbox_to_anchor=(0.5, -0.15), loc='upper center', ncol=2, frameon=True)
save_rel(fig, '79_alocacao_variacao_sst_r70_barras.png')

# 80: recriar rapidamente com mesma seed 42
yates_tuples = [(-1,-1,-1),(1,-1,-1),(-1,1,-1),(1,1,-1),(-1,-1,1),(1,-1,1),(-1,1,1),(1,1,1)]
cell_groups = [exp_df.loc[(exp_df['A']==a)&(exp_df['B']==b)&(exp_df['C']==c), 'GPA_Delta'].values.copy() for a,b,c in yates_tuples]
X = np.array([[1,-1,-1,1,-1,1,1,-1],[1,1,-1,-1,-1,-1,1,1],[1,-1,1,-1,-1,1,-1,1],[1,1,1,1,-1,-1,-1,-1],
              [1,-1,-1,1,1,-1,-1,1],[1,1,-1,-1,1,1,-1,-1],[1,-1,1,-1,1,-1,1,-1],[1,1,1,1,1,1,1,1]])
rng = np.random.default_rng(42)
boot_pm, boot_pe = np.zeros(5000), np.zeros(5000)
for b in range(5000):
    bg = [rng.choice(g, size=len(g), replace=True) for g in cell_groups]
    sm = float(np.sum(((X.T @ np.array([g.sum() for g in bg]))[1:]**2)/(8*70)))
    st = float(np.sum((np.concatenate(bg)-np.concatenate(bg).mean())**2))
    se = float(sum(np.sum((g-g.mean())**2) for g in bg))
    boot_pm[b], boot_pe[b] = (sm/st)*100, (se/st)*100
fig, ax = plt.subplots(figsize=(10, 5.0))
sns.histplot(boot_pm, bins=45, stat='density', kde=True, color='#2171b5', alpha=0.55,
             label=f'Modelo ($R^2$): 13.97% | Boot [{np.percentile(boot_pm,2.5):.1f}%; {np.percentile(boot_pm,97.5):.1f}%]', ax=ax)
sns.histplot(boot_pe, bins=45, stat='density', kde=True, color='#cb181d', alpha=0.55,
             label=f'Erro ($SSE/SST$): 86.03% | Boot [{np.percentile(boot_pe,2.5):.1f}%; {np.percentile(boot_pe,97.5):.1f}%]', ax=ax)
ax.axvline(13.97, color='#08306b', ls='--', lw=2, label='Observado Modelo (13.97%)')
ax.axvline(86.03, color='#67000d', ls='--', lw=2, label='Observado SSE (86.03%)')
ax.set_xlabel('Percentual da Variação Total (% de $SST$)')
ax.set_ylabel('Densidade Bootstrap ($B=5000$)')
ax.set_title('80. Distribuição Bootstrap: Modelo Explicado vs. Erro Experimental ($SSE$)', fontsize=12.5, weight='bold', pad=12)
ax.legend(bbox_to_anchor=(0.5, -0.17), loc='upper center', ncol=2, frameon=True)
save_rel(fig, '80_alocacao_variacao_bootstrap_sse_vs_modelo.png')

# ── 11) 81, 83, 84: ANCOVA e RSM (legenda abaixo) ────────────────────────────
df_m = pd.DataFrame(ancova_rsm['comparacao_modelos'])
fig, ax = plt.subplots(figsize=(10, 5.4))
y_m = np.arange(len(df_m))[::-1]
ax.barh(y_m, df_m['R2_Pct'], color='#2171b5', edgecolor='black', height=0.55, label='Variância Explicada ($R^2$ %)')
ax.barh(y_m, df_m['SSE_Pct'], left=df_m['R2_Pct'], color='#fcbba1', edgecolor='black', height=0.55, label='Erro Experimental ($SSE$ %)')
for idx, row in df_m.iterrows():
    yi = len(df_m)-1-idx
    ax.text(row['R2_Pct']/2, yi, f"{row['R2_Pct']:.1f}%", va='center', ha='center', color='white', weight='bold', fontsize=9)
    ax.text(row['R2_Pct']+row['SSE_Pct']/2, yi, f"SSE: {row['SSE_Pct']:.1f}% ($MS_{{erro}}={row['MS_Erro']:.4f}$)", va='center', ha='center', color='#67000d', weight='bold', fontsize=8.5)
ax.set_yticks(y_m)
ax.set_yticklabels(df_m['Modelo'], fontsize=9.5)
ax.set_xlim(0, 100)
ax.set_xlabel('Percentual da Variação Total (% de $SST$)')
ax.set_title('81. Redução do Erro Experimental ($SSE$): Fatorial $2^3$ vs. ANCOVA vs. RSM ($r=70$)', fontsize=12.5, weight='bold', pad=12)
ax.legend(bbox_to_anchor=(0.5, -0.15), loc='upper center', ncol=2, frameon=True)
save_rel(fig, '81_comparativo_r2_mse_fatorial_ancova_rsm.png')

# 83 e 84: RSM Quadrática
df_rsm_in = exp_df.copy()
m_s, m_g, m_a = df_rsm_in['Traditional_Study_Hours'].mean(), df_rsm_in['Weekly_GenAI_Hours'].mean(), df_rsm_in['Anxiety_Level_During_Exams'].mean()
df_rsm_in['xA'] = df_rsm_in['Traditional_Study_Hours'] - m_s
df_rsm_in['xB'] = df_rsm_in['Weekly_GenAI_Hours'] - m_g
df_rsm_in['xC'] = df_rsm_in['Anxiety_Level_During_Exams'] - m_a
m_quad = smf.ols('GPA_Delta ~ xA + xB + xC + I(xA**2) + I(xB**2) + I(xC**2) + xA:xB + xA:xC + xB:xC', data=df_rsm_in).fit()
b_q = m_quad.params

s_grid = np.linspace(df_rsm_in['Traditional_Study_Hours'].quantile(0.05), df_rsm_in['Traditional_Study_Hours'].quantile(0.95), 55)
g_grid = np.linspace(df_rsm_in['Weekly_GenAI_Hours'].quantile(0.05), df_rsm_in['Weekly_GenAI_Hours'].quantile(0.95), 55)
SS_g, GG_g = np.meshgrid(s_grid, g_grid)
xc_m = float(df_rsm_in['Anxiety_Level_During_Exams'].median()) - m_a
Z_p = (b_q['Intercept'] + b_q['xA']*(SS_g-m_s) + b_q['xB']*(GG_g-m_g) + b_q['xC']*xc_m
       + b_q['I(xA ** 2)']*((SS_g-m_s)**2) + b_q['I(xB ** 2)']*((GG_g-m_g)**2) + b_q['I(xC ** 2)']*(xc_m**2)
       + b_q['xA:xB']*(SS_g-m_s)*(GG_g-m_g) + b_q['xA:xC']*(SS_g-m_s)*xc_m + b_q['xB:xC']*(GG_g-m_g)*xc_m)
opt = ancova_rsm['rsm_ponto_otimo_p5_p95']

fig, ax = plt.subplots(figsize=(9.2, 6.2))
cf = ax.contourf(SS_g, GG_g, Z_p, levels=16, cmap='YlGnBu')
cs = ax.contour(SS_g, GG_g, Z_p, levels=10, colors='black', linewidths=0.7, alpha=0.6)
ax.clabel(cs, inline=True, fontsize=8, fmt='%.3f')
plt.colorbar(cf, ax=ax).set_label('$\\Delta$GPA Previsto (RSM Quadrática)')
ax.scatter(opt['Traditional_Study_Hours'], opt['Weekly_GenAI_Hours'], color='#d62728', s=130, marker='*', edgecolors='black', zorder=6, clip_on=False,
           label=f"Ótimo P5–P95 ({opt['Traditional_Study_Hours']:.1f}h Est., {opt['Weekly_GenAI_Hours']:.1f}h IA → {opt['Delta_GPA_Previsto']:+.3f})")
ax.axvline(med_A, color='#d62728', ls='--', lw=1.2, label=f'Mediana Estudo ({med_A:.2f}h)')
ax.axhline(med_B, color='#d62728', ls=':', lw=1.2, label=f'Mediana GenAI ({med_B:.2f}h)')
ax.set_xlabel('Horas Semanais de Estudo Tradicional')
ax.set_ylabel('Horas Semanais de Uso de GenAI')
ax.set_title('83. Superfície de Resposta (RSM): Contorno $\\Delta$GPA — Estudo vs. GenAI ($r=70$)', fontsize=12, weight='bold', pad=12)
ax.legend(bbox_to_anchor=(0.5, -0.14), loc='upper center', ncol=2, frameon=True)
save_rel(fig, '83_rsm_superficie_contorno_estudo_vs_genai.png')

study_seq = np.linspace(df_rsm_in['Traditional_Study_Hours'].quantile(0.02), df_rsm_in['Traditional_Study_Hours'].quantile(0.98), 80)
p_sum = m_quad.get_prediction(pd.DataFrame({'xA': study_seq-m_s, 'xB': np.zeros_like(study_seq), 'xC': np.zeros_like(study_seq)})).summary_frame(alpha=0.05)
fig, ax = plt.subplots(figsize=(9.5, 5.2))
ax.plot(study_seq, p_sum['mean'], color='#2171b5', lw=2.5, label='Curva RSM Quadrática')
ax.fill_between(study_seq, p_sum['mean_ci_lower'], p_sum['mean_ci_upper'], color='#9ecae1', alpha=0.45, label='IC 95%')
ax.axvline(med_A, color='#cb181d', ls='--', lw=1.5, label=f'Corte Mediano ({med_A:.2f}h)')
ax.set_xlabel('Horas Semanais de Estudo Tradicional')
ax.set_ylabel('$\\Delta$GPA Previsto')
ax.set_title('84. Efeito Contínuo e Curvatura (RSM) do Estudo Tradicional ($r=70$)', fontsize=12.5, weight='bold', pad=12)
ax.legend(bbox_to_anchor=(0.5, -0.16), loc='upper center', ncol=3, frameon=True)
save_rel(fig, '84_rsm_curva_marginal_estudo.png')

print("Todas as 18 figuras do relatório foram geradas com sucesso em Relatorio_Latex/figuras/.")
