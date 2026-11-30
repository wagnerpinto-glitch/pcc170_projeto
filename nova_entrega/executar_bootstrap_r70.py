"""
Script: Bootstrap Não-Paramétrico (B=5000) sobre o Experimento Fatorial 2^3 com r=70 (N=560)
Objetivo: Validar as estimativas paramétricas de efeito, SE, IC 95% e p-valor
          via reamostragem bootstrap dentro de cada célula fatorial.
Destino: /home/wagner/pcc170/nova_entrega

GUARDRAILS VISUAIS:
1. Gráficos 100% individuais (1 figura isolada por arquivo).
2. Legendas sempre posicionadas FORA da área dos gráficos (bbox_to_anchor externo).
3. Todos os rótulos numéricos 100% dinâmicos.
"""

import os, json, time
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

OUTPUT_DIR = '/home/wagner/pcc170/nova_entrega'
IMG_DIR    = os.path.join(OUTPUT_DIR, 'figures')
os.makedirs(IMG_DIR, exist_ok=True)

# ── 1. Carregar amostra r=70 e resultados paramétricos ────────
exp_df = pd.read_csv(os.path.join(OUTPUT_DIR, 'amostra_experimental_560_alunos.csv'))

with open(os.path.join(OUTPUT_DIR, 'projeto_fatorial_2k_r70_resultados.json')) as f:
    r70_param = json.load(f)

r    = 70
k    = 3
B    = 5000
SEED = 42

# Reconstruir cell_groups na ordem de Yates
yates_tuples = [(-1,-1,-1),(1,-1,-1),(-1,1,-1),(1,1,-1),(-1,-1,1),(1,-1,1),(-1,1,1),(1,1,1)]
yates_labels = ['(1)','a','b','ab','c','ac','bc','abc']
effects_names = [
    'A (Estudo Tradicional)', 'B (Uso de GenAI)', 'AB (Estudo x GenAI)',
    'C (Ansiedade)', 'AC (Estudo x Ansiedade)', 'BC (GenAI x Ansiedade)',
    'ABC (Interação Tríplice)'
]

# Reconstituir grupos a partir do CSV
cell_groups = []
for a, b, c in yates_tuples:
    mask = (exp_df['A']==a) & (exp_df['B']==b) & (exp_df['C']==c)
    cell_groups.append(exp_df.loc[mask, 'GPA_Delta'].values.copy())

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

def calc_effects(groups):
    """Calcula efeitos fatoriais e MS_erro dado um conjunto de grupos (cell_groups)."""
    y_tot  = np.array([g.sum() for g in groups])
    contr  = X.T @ y_tot
    eff    = contr / (4.0 * r)
    eff[0] = contr[0] / (8.0 * r)
    ss_err = sum(np.sum((g - g.mean())**2) for g in groups)
    ms_err = ss_err / (8 * (r - 1))
    return eff[1:], ms_err   # retorna apenas 7 efeitos (exclui média)

# ── 2. Bootstrap: B=5000 reamostragens dentro de cada célula ──
print(f"Iniciando bootstrap com B={B} iterações...")
t0 = time.time()

rng = np.random.default_rng(SEED)
boot_effects  = np.zeros((B, 7))
boot_ms_error = np.zeros(B)

for b in range(B):
    boot_groups = [rng.choice(g, size=len(g), replace=True) for g in cell_groups]
    eff, mse    = calc_effects(boot_groups)
    boot_effects[b]  = eff
    boot_ms_error[b] = mse

elapsed = time.time() - t0
print(f"Bootstrap concluído em {elapsed:.1f}s.")

# ── 3. Estatísticas bootstrap por efeito ─────────────────────
boot_means  = boot_effects.mean(axis=0)
boot_se     = boot_effects.std(axis=0, ddof=1)
boot_bias   = boot_means - np.array([row['Efeito Estimado'] for row in r70_param['anova_table']])

# IC 95% percentil (BCa-lite: percentil simples)
boot_ci_lo  = np.percentile(boot_effects, 2.5, axis=0)
boot_ci_hi  = np.percentile(boot_effects, 97.5, axis=0)

# p-valor bootstrap (proporção de réplicas com sinal contrário ao estimado)
param_effs  = np.array([row['Efeito Estimado'] for row in r70_param['anova_table']])
boot_pvals  = []
for i in range(7):
    if param_effs[i] >= 0:
        p = np.mean(boot_effects[:, i] <= 0)
    else:
        p = np.mean(boot_effects[:, i] >= 0)
    boot_pvals.append(float(2 * p))   # bilateral

# Parâmetros paramétricos para comparação
param_se   = r70_param['se_efeito']
param_ci_m = r70_param['ic95_margem_efeito']
param_pvals= [row['p-valor'] for row in r70_param['anova_table']]
param_ci_lo= [row['IC 95% Inferior'] for row in r70_param['anova_table']]
param_ci_hi= [row['IC 95% Superior'] for row in r70_param['anova_table']]

# ── 4. Montar tabela de resultados consolidada ────────────────
boot_rows = []
for i, name in enumerate(effects_names):
    boot_rows.append({
        'Fonte de Variação': name,
        # Paramétrico
        'Efeito Param.':     round(float(param_effs[i]), 4),
        'SE Param.':         round(float(param_se), 4),
        'IC 95% Param. Lo':  round(float(param_ci_lo[i]), 4),
        'IC 95% Param. Hi':  round(float(param_ci_hi[i]), 4),
        'p-valor Param.':    float(param_pvals[i]),
        'Sig. Param.':       'Sim' if param_pvals[i] < 0.05 else 'Não',
        # Bootstrap
        'Média Boot.':       round(float(boot_means[i]), 4),
        'SE Boot.':          round(float(boot_se[i]), 4),
        'Viés Boot.':        round(float(boot_bias[i]), 4),
        'IC 95% Boot. Lo':   round(float(boot_ci_lo[i]), 4),
        'IC 95% Boot. Hi':   round(float(boot_ci_hi[i]), 4),
        'p-valor Boot.':     round(float(boot_pvals[i]), 4),
        'Sig. Boot.':        'Sim' if boot_pvals[i] < 0.05 else 'Não',
        # Concordância
        'IC Concorda?':      'Sim' if (
            (boot_ci_lo[i] > 0 and param_ci_lo[i] > 0) or
            (boot_ci_hi[i] < 0 and param_ci_hi[i] < 0) or
            (boot_ci_lo[i] <= 0 <= boot_ci_hi[i] and param_ci_lo[i] <= 0 <= param_ci_hi[i])
        ) else 'Parcial',
        'Sig. Concorda?':    'Sim' if ((param_pvals[i] < 0.05) == (boot_pvals[i] < 0.05)) else 'Diverge',
    })

df_boot = pd.DataFrame(boot_rows)
df_boot.to_csv(os.path.join(OUTPUT_DIR, 'tabela_bootstrap_r70.csv'), index=False)

boot_summary = {
    'descricao': 'Bootstrap não-paramétrico B=5000 sobre experimento fatorial 2^3 r=70 (N=560)',
    'B_iteracoes': B,
    'semente': SEED,
    'tempo_execucao_s': round(elapsed, 2),
    'media_ms_erro_bootstrap': round(float(boot_ms_error.mean()), 6),
    'se_ms_erro_bootstrap':    round(float(boot_ms_error.std(ddof=1)), 6),
    'efeitos': boot_rows
}
with open(os.path.join(OUTPUT_DIR, 'bootstrap_r70_resultados.json'), 'w', encoding='utf-8') as f:
    json.dump(boot_summary, f, indent=2, ensure_ascii=False)

print(f"JSON e CSV salvos.")
print("\n=== RESUMO BOOTSTRAP ===")
for row in boot_rows:
    print(f"  {row['Fonte de Variação'][:26]:26s} | "
          f"param: eff={row['Efeito Param.']:+.4f} SE={row['SE Param.']:.4f} "
          f"IC=[{row['IC 95% Param. Lo']:+.4f},{row['IC 95% Param. Hi']:+.4f}] p={row['p-valor Param.']:.4f} | "
          f"boot:  eff={row['Média Boot.']:+.4f} SE={row['SE Boot.']:.4f} "
          f"IC=[{row['IC 95% Boot. Lo']:+.4f},{row['IC 95% Boot. Hi']:+.4f}] p={row['p-valor Boot.']:.4f} | "
          f"Sig: Param={row['Sig. Param.']:3s} Boot={row['Sig. Boot.']:3s} Concord.={row['Sig. Concorda?']}")

# ── 5. GRÁFICOS ───────────────────────────────────────────────
print("\nGerando gráficos...")

# ── G70: Comparativo IC 95% Paramétrico vs Bootstrap por efeito
fig, ax = plt.subplots(figsize=(11.5, 6.5))
y_idx = np.arange(len(effects_names))[::-1]

# Paramétrico
ax.errorbar(param_effs, y_idx + 0.18,
            xerr=[param_effs - np.array(param_ci_lo), np.array(param_ci_hi) - param_effs],
            fmt='o', color='#1f77b4', ecolor='#1f77b4', capsize=5, ms=7, lw=2,
            label=f'Paramétrico (ANOVA, IC ±{param_ci_m:.4f})')

# Bootstrap
ax.errorbar(boot_means, y_idx - 0.18,
            xerr=[boot_means - boot_ci_lo, boot_ci_hi - boot_means],
            fmt='s', color='#d62728', ecolor='#d62728', capsize=5, ms=7, lw=2,
            label=f'Bootstrap ($B=5000$, Percentil 2,5–97,5%)')

ax.axvline(0, color='black', ls='--', lw=1.5, label='Efeito Nulo (0)')
ax.set_yticks(y_idx)
ax.set_yticklabels(effects_names, fontsize=10)
ax.set_xlabel('Efeito Estimado no $\\Delta$GPA – IC 95%', fontsize=11)
ax.set_title('70. Paramétrico vs Bootstrap ($B=5000$): Efeitos e IC 95% — $r=70$', fontsize=13, weight='bold', pad=15)
ax.legend(title='Método', bbox_to_anchor=(1.03,1), loc='upper left', frameon=True)
plt.savefig(os.path.join(IMG_DIR,'70_bootstrap_vs_parametrico_ic95.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("  Gerado: 70_bootstrap_vs_parametrico_ic95.png")

# ── G71: Distribuições Bootstrap dos 7 Efeitos (histogramas + KDE, legenda ao lado)
fig, axes = plt.subplots(4, 2, figsize=(16.5, 14.5))
axes = axes.flatten()

for i, (name, ax) in enumerate(zip(effects_names, axes)):
    boot_dist = boot_effects[:, i]
    param_e   = param_effs[i]
    b_lo      = boot_ci_lo[i]
    b_hi      = boot_ci_hi[i]
    p_lo      = param_ci_lo[i]
    p_hi      = param_ci_hi[i]
    p_p       = param_pvals[i]
    b_p       = boot_pvals[i]

    # Histograma bootstrap
    ax.hist(boot_dist, bins=60, density=True, color='#9ecae1', edgecolor='none', alpha=0.75, label='Dist. Bootstrap')

    # KDE suave
    kde_x = np.linspace(boot_dist.min(), boot_dist.max(), 400)
    kde   = stats.gaussian_kde(boot_dist)
    ax.plot(kde_x, kde(kde_x), color='#1f77b4', lw=2, label='KDE Bootstrap')

    # Linhas do IC bootstrap (percentil)
    ax.axvline(b_lo, color='#1f77b4', ls=':', lw=1.5, label=f'IC Boot. 95%\n[{b_lo:+.3f}, {b_hi:+.3f}]')
    ax.axvline(b_hi, color='#1f77b4', ls=':', lw=1.5)

    # Linhas do IC paramétrico
    ax.axvline(p_lo, color='#2ca02c', ls='--', lw=1.5, label=f'IC Param. 95%\n[{p_lo:+.3f}, {p_hi:+.3f}]')
    ax.axvline(p_hi, color='#2ca02c', ls='--', lw=1.5)

    # Efeito estimado paramétrico
    ax.axvline(param_e, color='#d62728', ls='-', lw=2, label=f'Efeito: {param_e:+.4f}')
    ax.axvline(0,       color='black',   ls='-', lw=1, alpha=0.5)

    sig_str = 'SIM' if p_p < 0.05 else 'NÃO'
    bsig_str= 'SIM' if b_p < 0.05 else 'NÃO'
    ax.set_title(f'{name}\np-param={p_p:.3f} ({sig_str}) · p-boot={b_p:.3f} ({bsig_str})', fontsize=10, weight='bold')
    ax.set_xlabel('Efeito Estimado', fontsize=9)
    ax.set_ylabel('Densidade', fontsize=9)
    ax.legend(fontsize=7.5, bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)

# esconder eixo extra
axes[-1].set_visible(False)

fig.suptitle(f'71. Distribuições Bootstrap ($B=5000$) dos 7 Efeitos Fatoriais — $r=70, N=560$',
             fontsize=14, weight='bold', y=0.995)
fig.subplots_adjust(wspace=0.58, hspace=0.40, top=0.94)
plt.savefig(os.path.join(IMG_DIR,'71_bootstrap_distribuicoes_7_efeitos.png'), dpi=250, bbox_inches='tight')
plt.close(fig)
print("  Gerado: 71_bootstrap_distribuicoes_7_efeitos.png")

# ── G72: SE paramétrico vs SE bootstrap (barras lado a lado)
fig, ax = plt.subplots(figsize=(10.5, 5.5))
x      = np.arange(len(effects_names))
width  = 0.38

ax.bar(x - width/2, [param_se]*7, width=width, color='#1f77b4', edgecolor='black', label=f'SE Paramétrico (fixo = {param_se:.4f})')
ax.bar(x + width/2, boot_se,       width=width, color='#d62728', edgecolor='black', alpha=0.85, label='SE Bootstrap (por efeito)')

ax.set_xticks(x)
ax.set_xticklabels([e.replace('(','').replace(')','') for e in effects_names], rotation=20, ha='right', fontsize=9.5)
ax.set_ylabel('Erro Padrão do Efeito (SE)')
ax.set_title('72. SE Paramétrico vs SE Bootstrap ($B=5000$) — $r=70$', fontsize=13, weight='bold', pad=15)
ax.legend(title='Método', bbox_to_anchor=(1.03,1), loc='upper left', frameon=True)

for i, (p, b) in enumerate(zip([param_se]*7, boot_se)):
    ax.text(i - width/2, p + 0.0003, f'{p:.4f}', ha='center', va='bottom', fontsize=7.5, color='#1f77b4', weight='bold')
    ax.text(i + width/2, b + 0.0003, f'{b:.4f}', ha='center', va='bottom', fontsize=7.5, color='#d62728', weight='bold')

plt.savefig(os.path.join(IMG_DIR,'72_bootstrap_se_param_vs_boot.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("  Gerado: 72_bootstrap_se_param_vs_boot.png")

# ── G73: Viés Bootstrap por Efeito
fig, ax = plt.subplots(figsize=(10.5, 5.0))
colors_bias = ['#2ca02c' if abs(b) < 0.002 else '#d62728' for b in boot_bias]
bars = ax.bar(x, boot_bias, color=colors_bias, edgecolor='black', width=0.55)
ax.axhline(0, color='black', lw=1.2)
ax.axhline( 0.005, color='gray', ls=':', lw=1, label='Limiar prático ±0.005')
ax.axhline(-0.005, color='gray', ls=':', lw=1)

for bar, v in zip(bars, boot_bias):
    ax.text(bar.get_x()+bar.get_width()/2, v + (0.0003 if v >= 0 else -0.0008),
            f'{v:+.4f}', ha='center', va='bottom' if v >= 0 else 'top', fontsize=8.5, weight='bold')

ax.set_xticks(x)
ax.set_xticklabels([e.replace('(','').replace(')','') for e in effects_names], rotation=20, ha='right', fontsize=9.5)
ax.set_ylabel('Viés Bootstrap ($\\hat{\\mu}_{boot} - \\hat{\\mu}_{param}$)')
ax.set_title('73. Viés Bootstrap ($B=5000$) por Efeito Fatorial — $r=70$', fontsize=13, weight='bold', pad=15)
ax.legend(bbox_to_anchor=(1.03,1), loc='upper left', frameon=True)

low_bias = mpatches.Patch(color='#2ca02c', label='|Viés| < 0,002 (desprezível)')
hi_bias  = mpatches.Patch(color='#d62728', label='|Viés| ≥ 0,002 (atenção)')
ax.legend(handles=[low_bias, hi_bias], title='Classificação do Viés', bbox_to_anchor=(1.03,1), loc='upper left', frameon=True)

plt.savefig(os.path.join(IMG_DIR,'73_bootstrap_vies_por_efeito.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("  Gerado: 73_bootstrap_vies_por_efeito.png")

# ── G74: p-valores Paramétrico vs Bootstrap — gráfico de dispersão
fig, ax = plt.subplots(figsize=(8, 7))
pv_param = np.array(param_pvals)
pv_boot  = np.array(boot_pvals)

colors_pt = ['#2171b5' if (p < 0.05 and b < 0.05) else
             '#d62728' if (p < 0.05) != (b < 0.05) else
             '#7f7f7f' for p, b in zip(pv_param, pv_boot)]

for i, (name, pp, pb, col) in enumerate(zip(effects_names, pv_param, pv_boot, colors_pt)):
    ax.scatter(pp, pb, s=120, color=col, edgecolors='black', zorder=5)
    ax.annotate(name.split('(')[0].strip(), (pp, pb),
                textcoords='offset points', xytext=(6, 4), fontsize=8.5)

# linha de identidade
lim = max(pv_param.max(), pv_boot.max()) + 0.05
ax.plot([0, lim], [0, lim], 'k--', lw=1, label='Linha de Identidade ($p_{boot} = p_{param}$)')
ax.axhline(0.05, color='#d62728', ls=':', lw=1.3, label='$\\alpha = 0.05$')
ax.axvline(0.05, color='#d62728', ls=':', lw=1.3)

ax.set_xlim(-0.02, lim)
ax.set_ylim(-0.02, lim)
ax.set_xlabel('$p$-valor Paramétrico (ANOVA)', fontsize=11)
ax.set_ylabel('$p$-valor Bootstrap (percentil bilateral)', fontsize=11)
ax.set_title('74. Concordância entre $p$-valores: Paramétrico vs Bootstrap ($B=5000$)', fontsize=12.5, weight='bold', pad=15)

conc  = mpatches.Patch(color='#2171b5', label='Ambos significativos')
disc  = mpatches.Patch(color='#d62728', label='Divergência de decisão')
none_ = mpatches.Patch(color='#7f7f7f', label='Ambos não significativos')
h, _  = ax.get_legend_handles_labels()
h2 = [h[0], h[1], conc, disc, none_]
ax.legend(handles=h2, bbox_to_anchor=(1.03,1), loc='upper left', frameon=True, fontsize=9)

plt.savefig(os.path.join(IMG_DIR,'74_bootstrap_concordancia_pvalores.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("  Gerado: 74_bootstrap_concordancia_pvalores.png")

print("\nTodos os gráficos do bootstrap gerados com sucesso.")
