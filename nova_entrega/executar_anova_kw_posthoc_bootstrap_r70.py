"""
Script: ANOVA + Tukey HSD, Kruskal-Wallis + Dunn e Bootstrap (B = 5000) sobre r = 70 (N = 560)
Objetivo: Comparar os 8 tratamentos fatoriais (2^3) via abordagem paramétrica (ANOVA + Tukey HSD),
          não-paramétrica (Kruskal-Wallis + Pós-hoc de Dunn com ajuste de Holm e Bonferroni) e
          reamostragem Bootstrap (B = 5000) mantendo o histórico da rodada r = 70.
Destino: /home/wagner/pcc170/nova_entrega

GUARDRAILS VISUAIS:
1. Gráficos 100% individuais (1 figura isolada por arquivo).
2. Legendas sempre posicionadas FORA da área dos gráficos (bbox_to_anchor externo).
3. Rótulos, estatísticas e p-valores 100% dinâmicos.
"""

import os
import json
import time
import numpy as np
import pandas as pd
import scipy.stats as stats
from statsmodels.stats.multicomp import pairwise_tukeyhsd
from statsmodels.stats.multitest import multipletests
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.lines as mlines
import seaborn as sns

os.environ['MPLCONFIGDIR'] = '/tmp/mplconfig'
os.makedirs('/tmp/mplconfig', exist_ok=True)
sns.set_theme(style='whitegrid', font_scale=1.05)

OUTPUT_DIR = '/home/wagner/pcc170/nova_entrega'
IMG_DIR = os.path.join(OUTPUT_DIR, 'figures')
os.makedirs(IMG_DIR, exist_ok=True)

# ── 1. Carregar amostra experimental r = 70 (N = 560) ────────────────────────
exp_df = pd.read_csv(os.path.join(OUTPUT_DIR, 'amostra_experimental_560_alunos.csv'))

yates_labels = ['(1)', 'a', 'b', 'ab', 'c', 'ac', 'bc', 'abc']
yates_tuples = [(-1,-1,-1), (1,-1,-1), (-1,1,-1), (1,1,-1), (-1,-1,1), (1,-1,1), (-1,1,1), (1,1,1)]
tuple_to_label = dict(zip(yates_tuples, yates_labels))

exp_df['Tratamento'] = [
    tuple_to_label[(int(a), int(b), int(c))]
    for a, b, c in zip(exp_df['A'], exp_df['B'], exp_df['C'])
]

groups = [exp_df.loc[exp_df['Tratamento'] == lbl, 'GPA_Delta'].values for lbl in yates_labels]
N = len(exp_df)
k_groups = len(yates_labels)  # 8

# ── 2. ANOVA One-Way Paramétrica + Tamanhos de Efeito ────────────────────────
f_stat, p_anova = stats.f_oneway(*groups)

grand_mean = exp_df['GPA_Delta'].mean()
ss_between = sum(len(g) * (g.mean() - grand_mean)**2 for g in groups)
ss_within = sum(np.sum((g - g.mean())**2) for g in groups)
ss_total = np.sum((exp_df['GPA_Delta'].values - grand_mean)**2)
df_between = k_groups - 1       # 7
df_within = N - k_groups        # 552
ms_between = ss_between / df_between
ms_within = ss_within / df_within

eta_sq = ss_between / ss_total
omega_sq = (ss_between - df_between * ms_within) / (ss_total + ms_within)

# ── 3. Teste de Kruskal-Wallis + Tamanho de Efeito Epsilon² ──────────────────
h_stat, p_kw = stats.kruskal(*groups)
epsilon_sq = (h_stat - k_groups + 1) / (N - k_groups)

print(f"ANOVA One-Way : F({df_between}, {df_within}) = {f_stat:.4f}, p = {p_anova:.4e}, eta^2 = {eta_sq:.4f}, omega^2 = {omega_sq:.4f}")
print(f"Kruskal-Wallis: H(df={df_between}) = {h_stat:.4f}, p = {p_kw:.4e}, epsilon^2 = {epsilon_sq:.4f}")

# ── 4. Pós-Hoc Paramétrico: Tukey HSD (28 pares) ─────────────────────────────
tukey_res = pairwise_tukeyhsd(endog=exp_df['GPA_Delta'], groups=exp_df['Tratamento'], alpha=0.05)
tukey_df = pd.DataFrame(data=tukey_res._results_table.data[1:], columns=tukey_res._results_table.data[0])
tukey_df['meandiff'] = tukey_df['meandiff'].astype(float)
tukey_df['p-adj'] = tukey_df['p-adj'].astype(float)
tukey_df['lower'] = tukey_df['lower'].astype(float)
tukey_df['upper'] = tukey_df['upper'].astype(float)
tukey_df['reject'] = tukey_df['reject'].astype(bool)

# Mapear para ordem canônica de Yates (g1 < g2)
order_map = {lbl: i for i, lbl in enumerate(yates_labels)}
tukey_lookup = {}
for _, r_row in tukey_df.iterrows():
    g1, g2 = r_row['group1'], r_row['group2']
    if order_map[g1] > order_map[g2]:
        g1, g2 = g2, g1
        md = -r_row['meandiff']
        lo, hi = -r_row['upper'], -r_row['lower']
    else:
        md = r_row['meandiff']
        lo, hi = r_row['lower'], r_row['upper']
    tukey_lookup[(g1, g2)] = {
        'meandiff': float(md),
        'lower': float(lo),
        'upper': float(hi),
        'p_adj': float(r_row['p-adj']),
        'reject': bool(r_row['reject'])
    }

# ── 5. Pós-Hoc Não-Paramétrico: Teste de Dunn com Correção de Empates ────────
def dunn_posthoc(data_groups, labels):
    """
    Teste pós-hoc de Dunn (1964) para Kruskal-Wallis com fator de correção de empates
    e ajustes de Holm-Bonferroni e Bonferroni para comparações múltiplas.
    """
    all_vals = np.concatenate(data_groups)
    n_total = len(all_vals)
    ranks = stats.rankdata(all_vals, method='average')

    # Fator de correção de empates: sum(t^3 - t) / (12 * (N - 1))
    _, counts = np.unique(all_vals, return_counts=True)
    tie_term = np.sum(counts**3 - counts) / (12.0 * (n_total - 1.0))
    var_base = (n_total * (n_total + 1.0) / 12.0) - tie_term

    # Postos médios por grupo
    mean_ranks = []
    ns = []
    idx_start = 0
    for g in data_groups:
        n_g = len(g)
        mean_ranks.append(float(np.mean(ranks[idx_start:idx_start + n_g])))
        ns.append(n_g)
        idx_start += n_g

    pairs = []
    raw_pvals = []
    for i in range(len(labels)):
        for j in range(i + 1, len(labels)):
            diff_rank = mean_ranks[j] - mean_ranks[i]  # g2 - g1 para alinhar com meandiff
            se_dunn = np.sqrt(var_base * (1.0 / ns[i] + 1.0 / ns[j]))
            z_val = diff_rank / se_dunn
            p_raw = float(2.0 * stats.norm.sf(abs(z_val)))
            pairs.append({
                'g1': labels[i],
                'g2': labels[j],
                'mean_rank_1': round(mean_ranks[i], 2),
                'mean_rank_2': round(mean_ranks[j], 2),
                'rank_diff': round(diff_rank, 2),
                'z_dunn': round(float(z_val), 4),
                'p_raw': p_raw
            })
            raw_pvals.append(p_raw)

    _, p_holm, _, _ = multipletests(raw_pvals, alpha=0.05, method='holm')
    _, p_bonf, _, _ = multipletests(raw_pvals, alpha=0.05, method='bonferroni')

    dunn_lookup = {}
    for p_info, ph, pb in zip(pairs, p_holm, p_bonf):
        p_info['p_holm'] = float(ph)
        p_info['p_bonf'] = float(pb)
        p_info['reject_holm'] = bool(ph < 0.05)
        p_info['reject_bonf'] = bool(pb < 0.05)
        dunn_lookup[(p_info['g1'], p_info['g2'])] = p_info

    return dunn_lookup, mean_ranks

dunn_lookup, mean_ranks = dunn_posthoc(groups, yates_labels)

# ── 6. Bootstrap (B = 5000): ANOVA F, Kruskal-Wallis H, Médias, Medianas e 28 Pares
B = 5000
SEED = 42
rng = np.random.default_rng(SEED)
t0 = time.time()

boot_f_stats = np.zeros(B)
boot_h_stats = np.zeros(B)
boot_means = np.zeros((B, k_groups))
boot_medians = np.zeros((B, k_groups))

for b in range(B):
    b_groups = [rng.choice(g, size=len(g), replace=True) for g in groups]
    boot_means[b] = [g.mean() for g in b_groups]
    boot_medians[b] = [np.median(g) for g in b_groups]
    boot_f_stats[b], _ = stats.f_oneway(*b_groups)
    boot_h_stats[b], _ = stats.kruskal(*b_groups)

elapsed_boot = time.time() - t0
print(f"Bootstrap (B={B}) para ANOVA, Kruskal-Wallis e 28 pares concluído em {elapsed_boot:.2f}s.")

# ── 7. Consolidar Tabela dos 28 Pares (Tukey + Dunn + Bootstrap) ─────────────
pairwise_rows = []
for i in range(k_groups):
    for j in range(i + 1, k_groups):
        g1, g2 = yates_labels[i], yates_labels[j]
        tk = tukey_lookup[(g1, g2)]
        dn = dunn_lookup[(g1, g2)]

        # Diferenças bootstrap (g2 - g1)
        b_meandiff = boot_means[:, j] - boot_means[:, i]
        b_meddiff = boot_medians[:, j] - boot_medians[:, i]

        b_md_lo, b_md_hi = np.percentile(b_meandiff, [2.5, 97.5])
        b_med_lo, b_med_hi = np.percentile(b_meddiff, [2.5, 97.5])

        # p-valor bootstrap bilateral para diferença de médias
        obs_md = tk['meandiff']
        p_boot_raw = 2.0 * (np.mean(b_meandiff <= 0) if obs_md >= 0 else np.mean(b_meandiff >= 0))
        p_boot_raw = min(float(p_boot_raw), 1.0)

        pairwise_rows.append({
            'Par': f"{g2} - {g1}",
            'Grupo_1': g1,
            'Grupo_2': g2,
            'Diff_Medias': round(tk['meandiff'], 4),
            'Tukey_IC95_Lo': round(tk['lower'], 4),
            'Tukey_IC95_Hi': round(tk['upper'], 4),
            'Tukey_p_adj': round(tk['p_adj'], 6),
            'Tukey_Sig': 'Sim' if tk['reject'] else 'Não',
            'Dunn_Z': dn['z_dunn'],
            'Dunn_p_raw': round(dn['p_raw'], 6),
            'Dunn_p_Holm': round(dn['p_holm'], 6),
            'Dunn_p_Bonf': round(dn['p_bonf'], 6),
            'Dunn_Sig_Holm': 'Sim' if dn['reject_holm'] else 'Não',
            'Boot_Diff_Medias_IC95_Lo': round(float(b_md_lo), 4),
            'Boot_Diff_Medias_IC95_Hi': round(float(b_md_hi), 4),
            'Boot_Diff_Medianas': round(float(np.median(groups[j]) - np.median(groups[i])), 4),
            'Boot_Diff_Medianas_IC95_Lo': round(float(b_med_lo), 4),
            'Boot_Diff_Medianas_IC95_Hi': round(float(b_med_hi), 4),
            'Boot_p_raw': round(p_boot_raw, 4),
            'Concordancia_Tukey_Dunn': 'Sim' if (tk['reject'] == dn['reject_holm']) else 'Diverge'
        })

df_pairs = pd.DataFrame(pairwise_rows)
# Ajuste de Holm também sobre os p-valores bootstrap para comparação justa
_, boot_p_holm, _, _ = multipletests(df_pairs['Boot_p_raw'].values, alpha=0.05, method='holm')
df_pairs['Boot_p_Holm'] = np.round(boot_p_holm, 4)
df_pairs['Boot_Sig_Holm'] = np.where(df_pairs['Boot_p_Holm'] < 0.05, 'Sim', 'Não')

df_pairs.to_csv(os.path.join(OUTPUT_DIR, 'tabela_posthoc_tukey_dunn_bootstrap_r70.csv'), index=False)

# Resumo por tratamento com Bootstrap IC 95% para média e mediana
treat_summary_rows = []
for i, lbl in enumerate(yates_labels):
    g = groups[i]
    m_lo, m_hi = np.percentile(boot_means[:, i], [2.5, 97.5])
    md_lo, md_hi = np.percentile(boot_medians[:, i], [2.5, 97.5])
    treat_summary_rows.append({
        'Tratamento': lbl,
        'n': len(g),
        'Media': round(float(g.mean()), 4),
        'Media_Boot_IC95_Lo': round(float(m_lo), 4),
        'Media_Boot_IC95_Hi': round(float(m_hi), 4),
        'Mediana': round(float(np.median(g)), 4),
        'Mediana_Boot_IC95_Lo': round(float(md_lo), 4),
        'Mediana_Boot_IC95_Hi': round(float(md_hi), 4),
        'Posto_Medio_KW': round(mean_ranks[i], 2),
        'DP': round(float(g.std(ddof=1)), 4)
    })
df_treat_sum = pd.DataFrame(treat_summary_rows)

# Compact Letter Display (CLD) simples a partir das matrizes de não-rejeição
def compute_cld(labels, non_sig_matrix):
    """Gera agrupamento por letras (CLD) onde tratamentos que compartilham uma letra não diferem (p >= 0.05)."""
    # Ordenar por média decrescente
    means_dict = {lbl: float(groups[i].mean()) for i, lbl in enumerate(labels)}
    sorted_lbls = sorted(labels, key=lambda x: means_dict[x], reverse=True)
    idx_map = {lbl: i for i, lbl in enumerate(labels)}

    cliques = []
    for lbl in sorted_lbls:
        placed = False
        for c in cliques:
            if all(non_sig_matrix[idx_map[lbl], idx_map[other]] for other in c):
                c.append(lbl)
                placed = True
        if not placed:
            # Iniciar novo grupo tentando incluir anteriores compatíveis
            new_c = [other for other in sorted_lbls if other == lbl or non_sig_matrix[idx_map[lbl], idx_map[other]]]
            # Filtrar para garantir que todos no grupo são mutuamente não-significativos
            valid_c = [lbl]
            for cand in sorted_lbls:
                if cand != lbl and all(non_sig_matrix[idx_map[cand], idx_map[x]] for x in valid_c):
                    valid_c.append(cand)
            cliques.append(valid_c)

    # Remover subconjuntos redundantes
    unique_cliques = []
    for c in cliques:
        s_c = set(c)
        if not any(s_c < set(other) for other in cliques):
            if s_c not in [set(u) for u in unique_cliques]:
                unique_cliques.append(c)

    letters = 'abcdefghijklmnopqrstuvwxyz'
    cld_map = {lbl: '' for lbl in labels}
    for li, c in enumerate(unique_cliques):
        for lbl in set(c):
            cld_map[lbl] += letters[li]
    return cld_map

ns_tukey = np.ones((k_groups, k_groups), dtype=bool)
ns_dunn = np.ones((k_groups, k_groups), dtype=bool)
for i in range(k_groups):
    for j in range(i + 1, k_groups):
        g1, g2 = yates_labels[i], yates_labels[j]
        if tukey_lookup[(g1, g2)]['reject']:
            ns_tukey[i, j] = ns_tukey[j, i] = False
        if dunn_lookup[(g1, g2)]['reject_holm']:
            ns_dunn[i, j] = ns_dunn[j, i] = False

cld_tukey = compute_cld(yates_labels, ns_tukey)
cld_dunn = compute_cld(yates_labels, ns_dunn)
df_treat_sum['CLD_Tukey'] = [cld_tukey[lbl] for lbl in yates_labels]
df_treat_sum['CLD_Dunn_Holm'] = [cld_dunn[lbl] for lbl in yates_labels]
df_treat_sum.to_csv(os.path.join(OUTPUT_DIR, 'tabela_tratamentos_cld_bootstrap_r70.csv'), index=False)

summary_json = {
    'amostra': 'r=70 por célula (N=560)',
    'B_bootstrap': B,
    'semente_bootstrap': SEED,
    'tempo_bootstrap_s': round(elapsed_boot, 2),
    'anova_oneway': {
        'F': round(float(f_stat), 4),
        'df_entre': df_between,
        'df_dentro': df_within,
        'p_valor': float(p_anova),
        'eta_quadrado': round(float(eta_sq), 4),
        'omega_quadrado': round(float(omega_sq), 4),
        'bootstrap_F_media': round(float(boot_f_stats.mean()), 4),
        'bootstrap_F_IC95': [round(float(x), 4) for x in np.percentile(boot_f_stats, [2.5, 97.5])]
    },
    'kruskal_wallis': {
        'H': round(float(h_stat), 4),
        'df': df_between,
        'p_valor': float(p_kw),
        'epsilon_quadrado': round(float(epsilon_sq), 4),
        'bootstrap_H_media': round(float(boot_h_stats.mean()), 4),
        'bootstrap_H_IC95': [round(float(x), 4) for x in np.percentile(boot_h_stats, [2.5, 97.5])]
    },
    'resumo_posthoc': {
        'total_pares': len(df_pairs),
        'sig_tukey_hsd': int((df_pairs['Tukey_Sig'] == 'Sim').sum()),
        'sig_dunn_holm': int((df_pairs['Dunn_Sig_Holm'] == 'Sim').sum()),
        'sig_bootstrap_holm': int((df_pairs['Boot_Sig_Holm'] == 'Sim').sum()),
        'concordancia_tukey_vs_dunn_pct': round(float((df_pairs['Concordancia_Tukey_Dunn'] == 'Sim').mean() * 100), 2)
    },
    'tratamentos': df_treat_sum.to_dict(orient='records'),
    'pares_28': df_pairs.to_dict(orient='records')
}

with open(os.path.join(OUTPUT_DIR, 'anova_kruskal_posthoc_bootstrap_r70.json'), 'w', encoding='utf-8') as f:
    json.dump(summary_json, f, indent=2, ensure_ascii=False)

print(f"Pares significativos: Tukey={summary_json['resumo_posthoc']['sig_tukey_hsd']}/28 | "
      f"Dunn(Holm)={summary_json['resumo_posthoc']['sig_dunn_holm']}/28 | "
      f"Bootstrap(Holm)={summary_json['resumo_posthoc']['sig_bootstrap_holm']}/28 | "
      f"Concordância Tukey vs Dunn = {summary_json['resumo_posthoc']['concordancia_tukey_vs_dunn_pct']}%")

# ── 8. GRÁFICOS INDIVIDUAIS COM GUARDRAILS ────────────────────────────────────
# GRÁFICO 75: Tukey HSD 95% CI Forest Plot (28 pares ordenados por diferença)
df_plot75 = df_pairs.sort_values('Diff_Medias', ascending=True).reset_index(drop=True)
fig, ax = plt.subplots(figsize=(11, 9.5))
y_pos = np.arange(len(df_plot75))

for idx, row in df_plot75.iterrows():
    col = '#2171b5' if row['Tukey_Sig'] == 'Sim' else '#969696'
    ax.errorbar(
        row['Diff_Medias'], idx,
        xerr=[[row['Diff_Medias'] - row['Tukey_IC95_Lo']], [row['Tukey_IC95_Hi'] - row['Diff_Medias']]],
        fmt='o', color=col, ecolor=col, capsize=3.5, markersize=5.5, linewidth=1.6
    )

ax.axvline(0, color='#cb181d', linestyle='--', linewidth=1.5, label='Diferença Nula (0,000)')
ax.set_yticks(y_pos)
ax.set_yticklabels(df_plot75['Par'], fontsize=9)
ax.set_xlabel('Diferença de Médias no $\\Delta$GPA com IC 95% (Tukey HSD)', fontsize=11)
ax.set_title('75. Pós-Hoc Paramétrico Tukey HSD: Todos os 28 Pares ($r = 70, N = 560$)', fontsize=13, weight='bold', pad=15)

sig_p = mpatches.Patch(color='#2171b5', label=f"Significativo ($p_{{adj}} < 0,05$: {summary_json['resumo_posthoc']['sig_tukey_hsd']} pares)")
ns_p = mpatches.Patch(color='#969696', label=f"Não Significativo ({28 - summary_json['resumo_posthoc']['sig_tukey_hsd']} pares)")
h75, _ = ax.get_legend_handles_labels()
h75.extend([sig_p, ns_p])
ax.legend(handles=h75, title='Decisão Tukey HSD', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)
plt.savefig(os.path.join(IMG_DIR, '75_anova_tukey_hsd_28_pares.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 75_anova_tukey_hsd_28_pares.png")

# GRÁFICO 76: Matriz Heatmap dos p-valores Ajustados de Dunn (Holm)
mat_dunn = np.ones((k_groups, k_groups))
for _, row in df_pairs.iterrows():
    i = yates_labels.index(row['Grupo_1'])
    j = yates_labels.index(row['Grupo_2'])
    mat_dunn[i, j] = row['Dunn_p_Holm']
    mat_dunn[j, i] = row['Dunn_p_Holm']

mask_upper = np.triu(np.ones_like(mat_dunn, dtype=bool))
fig, ax = plt.subplots(figsize=(9.5, 7.5))
sns.heatmap(
    mat_dunn, mask=mask_upper, annot=True, fmt='.3f',
    cmap='RdYlGn_r', vmin=0, vmax=0.15, center=0.05,
    xticklabels=yates_labels, yticklabels=yates_labels,
    linewidths=0.6, linecolor='white',
    cbar_kws={'label': '$p$-valor Ajustado (Dunn + Holm)'}, ax=ax
)
ax.set_title('76. Pós-Hoc Não-Paramétrico de Dunn (Ajuste de Holm) — Matriz de $p$-valores ($r = 70$)',
             fontsize=12.5, weight='bold', pad=15)
ax.set_xlabel('Tratamento (Notação de Yates)')
ax.set_ylabel('Tratamento (Notação de Yates)')
plt.savefig(os.path.join(IMG_DIR, '76_dunn_kruskal_wallis_pvalores_28_pares.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 76_dunn_kruskal_wallis_pvalores_28_pares.png")

# GRÁFICO 77: Concordância Tukey HSD vs Dunn (Holm) em -log10(p_adj)
fig, ax = plt.subplots(figsize=(9.5, 7))
eps = 1e-12
x_tk = -np.log10(np.clip(df_pairs['Tukey_p_adj'].values, eps, 1.0))
y_dn = -np.log10(np.clip(df_pairs['Dunn_p_Holm'].values, eps, 1.0))
thr = -np.log10(0.05)

for idx, row in df_pairs.iterrows():
    both_sig = (row['Tukey_Sig'] == 'Sim') and (row['Dunn_Sig_Holm'] == 'Sim')
    diverge = (row['Tukey_Sig'] != row['Dunn_Sig_Holm'])
    col = '#2171b5' if both_sig else ('#d62728' if diverge else '#7f7f7f')
    ax.scatter(x_tk[idx], y_dn[idx], s=95, color=col, edgecolors='black', zorder=5)
    if both_sig or diverge:
        ax.annotate(row['Par'], (x_tk[idx], y_dn[idx]), textcoords='offset points', xytext=(5, 4), fontsize=8)

lim_max = max(x_tk.max(), y_dn.max()) + 0.5
ax.plot([0, lim_max], [0, lim_max], 'k--', lw=1.2, label='Identidade ($p_{Dunn} = p_{Tukey}$)')
ax.axvline(thr, color='#cb181d', ls=':', lw=1.4, label='$\\alpha = 0,05$ ($-\\log_{10} = 1,30$)')
ax.axhline(thr, color='#cb181d', ls=':', lw=1.4)

ax.set_xlabel('$-\\log_{10}(p_{adj})$ Tukey HSD (Paramétrico)', fontsize=11)
ax.set_ylabel('$-\\log_{10}(p_{adj})$ Dunn Holm (Não-Paramétrico)', fontsize=11)
ax.set_title('77. Concordância Pós-Hoc: Tukey HSD vs Dunn (Holm) nos 28 Pares ($r = 70$)',
             fontsize=12.5, weight='bold', pad=15)

p_both = mpatches.Patch(color='#2171b5', label='Ambos Significativos')
p_div = mpatches.Patch(color='#d62728', label='Divergência de Decisão')
p_none = mpatches.Patch(color='#7f7f7f', label='Ambos Não Significativos')
h77, _ = ax.get_legend_handles_labels()
h77.extend([p_both, p_div, p_none])
ax.legend(handles=h77, title='Classificação', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)
plt.savefig(os.path.join(IMG_DIR, '77_comparativo_tukey_vs_dunn_vs_bootstrap_28_pares.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 77_comparativo_tukey_vs_dunn_vs_bootstrap_28_pares.png")

# GRÁFICO 78: Médias e Medianas com IC 95% Bootstrap + Letras CLD (Tukey / Dunn)
df_t_ord = df_treat_sum.sort_values('Media', ascending=True).reset_index(drop=True)
fig, ax = plt.subplots(figsize=(10.5, 6))
y_t = np.arange(len(df_t_ord))

ax.errorbar(
    df_t_ord['Media'], y_t + 0.14,
    xerr=[df_t_ord['Media'] - df_t_ord['Media_Boot_IC95_Lo'], df_t_ord['Media_Boot_IC95_Hi'] - df_t_ord['Media']],
    fmt='o', color='#1f77b4', ecolor='#1f77b4', capsize=5, ms=7, lw=2,
    label='Média + IC 95% Bootstrap ($B=5000$)'
)
ax.errorbar(
    df_t_ord['Mediana'], y_t - 0.14,
    xerr=[df_t_ord['Mediana'] - df_t_ord['Mediana_Boot_IC95_Lo'], df_t_ord['Mediana_Boot_IC95_Hi'] - df_t_ord['Mediana']],
    fmt='s', color='#2ca02c', ecolor='#2ca02c', capsize=5, ms=6.5, lw=2,
    label='Mediana + IC 95% Bootstrap ($B=5000$)'
)

for idx, row in df_t_ord.iterrows():
    x_txt = max(row['Media_Boot_IC95_Hi'], row['Mediana_Boot_IC95_Hi']) + 0.008
    ax.text(x_txt, idx, f"Tukey: [{row['CLD_Tukey']}] | Dunn: [{row['CLD_Dunn_Holm']}]",
            va='center', fontsize=8.5, weight='bold', color='#333333')

ax.set_yticks(y_t)
ax.set_yticklabels(df_t_ord['Tratamento'], fontsize=10.5, weight='bold')
ax.set_xlim(0.05, df_t_ord['Media_Boot_IC95_Hi'].max() + 0.14)
ax.set_xlabel('$\\Delta$GPA Estimado com IC 95% Bootstrap ($B = 5000$)', fontsize=11)
ax.set_title('78. Médias, Medianas Bootstrap e Agrupamentos Pós-Hoc (CLD) — $r = 70$',
             fontsize=12.5, weight='bold', pad=15)
ax.legend(title='Estimadores ($B=5000$)', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)
plt.savefig(os.path.join(IMG_DIR, '78_tratamentos_r70_medias_medianas_cld.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 78_tratamentos_r70_medias_medianas_cld.png")

print("Script ANOVA + Kruskal-Wallis + Pós-Hoc + Bootstrap concluído com sucesso.")
