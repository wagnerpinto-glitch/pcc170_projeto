"""
Script: Alocação da Variação (SST) e Erro Experimental (SSE) — r = 70 com Bootstrap (B = 5000)
Objetivo: Decompor integralmente a Soma de Quadrados Total (SST) nos 7 termos fatoriais
          (A, B, AB, C, AC, BC, ABC), no Modelo Global e no Erro Experimental (SSE),
          comparando a solução paramétrica (r = 70, N = 560) com a distribuição Bootstrap (B = 5000).
Destino: /home/wagner/pcc170/nova_entrega

GUARDRAILS VISUAIS:
1. Gráficos 100% individuais (1 figura isolada por arquivo).
2. Legendas sempre posicionadas FORA da área dos gráficos (bbox_to_anchor externo).
3. Rótulos, valores e ICs 100% dinâmicos.
"""

import os
import json
import time
import numpy as np
import pandas as pd
import scipy.stats as stats
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns

os.environ['MPLCONFIGDIR'] = '/tmp/mplconfig'
os.makedirs('/tmp/mplconfig', exist_ok=True)
sns.set_theme(style='whitegrid', font_scale=1.05)

OUTPUT_DIR = '/home/wagner/pcc170/nova_entrega'
IMG_DIR = os.path.join(OUTPUT_DIR, 'figures')
os.makedirs(IMG_DIR, exist_ok=True)

# ── 1. Carregar amostra r = 70 (N = 560) ─────────────────────────────────────
exp_df = pd.read_csv(os.path.join(OUTPUT_DIR, 'amostra_experimental_560_alunos.csv'))

r = 70
B = 5000
SEED = 42

yates_tuples = [(-1,-1,-1), (1,-1,-1), (-1,1,-1), (1,1,-1), (-1,-1,1), (1,-1,1), (-1,1,1), (1,1,1)]
cell_groups = [
    exp_df.loc[(exp_df['A'] == a) & (exp_df['B'] == b) & (exp_df['C'] == c), 'GPA_Delta'].values.copy()
    for a, b, c in yates_tuples
]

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

source_names = [
    'A (Estudo Tradicional)',
    'B (Uso de GenAI)',
    'AB (Estudo x GenAI)',
    'C (Ansiedade)',
    'AC (Estudo x Ansiedade)',
    'BC (GenAI x Ansiedade)',
    'ABC (Interação Tríplice)'
]

def compute_ss_decomposition(groups):
    """Retorna SS dos 7 termos, SS_Modelo, SSE (Erro Experimental), SST e % de alocação."""
    y_tot = np.array([g.sum() for g in groups])
    contrasts = X.T @ y_tot
    ss_terms = (contrasts[1:] ** 2) / (8.0 * r)
    ss_model = float(np.sum(ss_terms))
    ss_error = float(sum(np.sum((g - g.mean()) ** 2) for g in groups))
    all_y = np.concatenate(groups)
    ss_total = float(np.sum((all_y - all_y.mean()) ** 2))
    pct_terms = (ss_terms / ss_total) * 100.0
    pct_model = (ss_model / ss_total) * 100.0
    pct_error = (ss_error / ss_total) * 100.0
    return ss_terms, ss_model, ss_error, ss_total, pct_terms, pct_model, pct_error

# ── 2. Decomposição Paramétrica (r = 70) ─────────────────────────────────────
ss_terms_obs, ss_model_obs, ss_error_obs, ss_total_obs, pct_terms_obs, pct_model_obs, pct_error_obs = compute_ss_decomposition(cell_groups)

# ── 3. Bootstrap (B = 5000) sobre a Alocação da Variação ─────────────────────
t0 = time.time()
rng = np.random.default_rng(SEED)

boot_ss_terms = np.zeros((B, 7))
boot_ss_model = np.zeros(B)
boot_ss_error = np.zeros(B)
boot_ss_total = np.zeros(B)
boot_pct_terms = np.zeros((B, 7))
boot_pct_model = np.zeros(B)
boot_pct_error = np.zeros(B)

for b in range(B):
    b_groups = [rng.choice(g, size=len(g), replace=True) for g in cell_groups]
    st, sm, se, stot, pt, pm, pe = compute_ss_decomposition(b_groups)
    boot_ss_terms[b] = st
    boot_ss_model[b] = sm
    boot_ss_error[b] = se
    boot_ss_total[b] = stot
    boot_pct_terms[b] = pt
    boot_pct_model[b] = pm
    boot_pct_error[b] = pe

elapsed = time.time() - t0
print(f"Alocação da Variação + Bootstrap (B={B}) concluído em {elapsed:.2f}s.")

# ── 4. Tabela Consolidada de Alocação da Variação ────────────────────────────
def summarize_row(label, gl, ss_obs, pct_obs, boot_ss_vec, boot_pct_vec):
    ss_lo, ss_hi = np.percentile(boot_ss_vec, [2.5, 97.5])
    pct_lo, pct_hi = np.percentile(boot_pct_vec, [2.5, 97.5])
    return {
        'Fonte_de_Variacao': label,
        'GL': int(gl),
        'SS_Parametrico': round(float(ss_obs), 6),
        'MS_Parametrico': round(float(ss_obs / gl), 6),
        'Alocacao_SST_Param_Pct': round(float(pct_obs), 2),
        'SS_Boot_Media': round(float(boot_ss_vec.mean()), 6),
        'SS_Boot_SE': round(float(boot_ss_vec.std(ddof=1)), 6),
        'SS_Boot_IC95_Lo': round(float(ss_lo), 6),
        'SS_Boot_IC95_Hi': round(float(ss_hi), 6),
        'Alocacao_Boot_Media_Pct': round(float(boot_pct_vec.mean()), 2),
        'Alocacao_Boot_SE_Pct': round(float(boot_pct_vec.std(ddof=1)), 2),
        'Alocacao_Boot_Vies_Pct': round(float(boot_pct_vec.mean() - pct_obs), 2),
        'Alocacao_Boot_IC95_Lo_Pct': round(float(pct_lo), 2),
        'Alocacao_Boot_IC95_Hi_Pct': round(float(pct_hi), 2),
    }

rows = []
for i, name in enumerate(source_names):
    rows.append(summarize_row(name, 1, ss_terms_obs[i], pct_terms_obs[i], boot_ss_terms[:, i], boot_pct_terms[:, i]))

rows.append(summarize_row('Modelo Global (Tratamentos)', 7, ss_model_obs, pct_model_obs, boot_ss_model, boot_pct_model))
rows.append(summarize_row('Erro Experimental (SSE / Resíduos)', 552, ss_error_obs, pct_error_obs, boot_ss_error, boot_pct_error))
rows.append(summarize_row('Total Corrigido (SST)', 559, ss_total_obs, 100.0, boot_ss_total, np.full(B, 100.0)))

df_alloc = pd.DataFrame(rows)
df_alloc.to_csv(os.path.join(OUTPUT_DIR, 'tabela_alocacao_variacao_r70_bootstrap.csv'), index=False)

summary_json = {
    'descricao': 'Alocação da Variação (SST) e Erro Experimental (SSE) — r=70 (N=560) com Bootstrap B=5000',
    'r_replicates': r,
    'N_total': 8 * r,
    'B_bootstrap': B,
    'semente': SEED,
    'tempo_execucao_s': round(elapsed, 2),
    'tabela_alocacao': rows
}
with open(os.path.join(OUTPUT_DIR, 'alocacao_variacao_r70_bootstrap.json'), 'w', encoding='utf-8') as f:
    json.dump(summary_json, f, indent=2, ensure_ascii=False)

print("\n=== ALOCAÇÃO DA VARIAÇÃO (SST) — PARAMÉTRICO vs BOOTSTRAP ===")
for row in rows:
    print(f"{row['Fonte_de_Variacao']:34s} | GL={row['GL']:3d} | SS={row['SS_Parametrico']:9.6f} ({row['Alocacao_SST_Param_Pct']:6.2f}%) | "
          f"Boot %={row['Alocacao_Boot_Media_Pct']:6.2f}% IC95=[{row['Alocacao_Boot_IC95_Lo_Pct']:5.2f}%, {row['Alocacao_Boot_IC95_Hi_Pct']:5.2f}%]")

# ── 5. GRÁFICOS COM GUARDRAILS ───────────────────────────────────────────────
# GRÁFICO 79: Alocação da Variação (% de SST) — Paramétrico vs Bootstrap (7 termos + SSE)
plot_rows = [r_item for r_item in rows if r_item['Fonte_de_Variacao'] not in ('Modelo Global (Tratamentos)', 'Total Corrigido (SST)')]
df_p79 = pd.DataFrame(plot_rows).iloc[::-1].reset_index(drop=True)

fig, ax = plt.subplots(figsize=(11.5, 6.2))
y_idx = np.arange(len(df_p79))

ax.barh(y_idx + 0.16, df_p79['Alocacao_SST_Param_Pct'], height=0.32, color='#1f77b4', edgecolor='black',
        label='Paramétrico ($SS / SST$)')
ax.barh(y_idx - 0.16, df_p79['Alocacao_Boot_Media_Pct'], height=0.32, color='#ff7f0e', edgecolor='black', alpha=0.85,
        xerr=[
            df_p79['Alocacao_Boot_Media_Pct'] - df_p79['Alocacao_Boot_IC95_Lo_Pct'],
            df_p79['Alocacao_Boot_IC95_Hi_Pct'] - df_p79['Alocacao_Boot_Media_Pct']
        ],
        capsize=4, label='Bootstrap ($B=5000$) Média + IC 95%')

for i, row in df_p79.iterrows():
    ax.text(max(row['Alocacao_SST_Param_Pct'], row['Alocacao_Boot_IC95_Hi_Pct']) + 1.2, i,
            f"Param: {row['Alocacao_SST_Param_Pct']:.2f}% | Boot: {row['Alocacao_Boot_Media_Pct']:.2f}% [{row['Alocacao_Boot_IC95_Lo_Pct']:.1f}–{row['Alocacao_Boot_IC95_Hi_Pct']:.1f}%]",
            va='center', fontsize=8.5, weight='bold')

ax.set_yticks(y_idx)
ax.set_yticklabels(df_p79['Fonte_de_Variacao'], fontsize=10)
ax.set_xlim(0, 122)
ax.set_xlabel('Alocação da Variação Total (% de $SST$)', fontsize=11)
ax.set_title('79. Alocação da Variação ($SST$) e Erro Experimental ($SSE$) — $r = 70$ com Bootstrap ($B = 5000$)',
             fontsize=12.5, weight='bold', pad=15)
ax.legend(title='Método de Estimação', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)
plt.savefig(os.path.join(IMG_DIR, '79_alocacao_variacao_sst_r70_barras.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 79_alocacao_variacao_sst_r70_barras.png")

# GRÁFICO 80: Distribuições Bootstrap (% de SST) — Modelo Explicado vs Erro Experimental (SSE)
fig, ax = plt.subplots(figsize=(10.5, 5.5))
sns.histplot(boot_pct_model, bins=45, stat='density', kde=True, color='#2171b5', alpha=0.55,
             label=f'Modelo Global ($R^2$): {pct_model_obs:.2f}% | Boot [{np.percentile(boot_pct_model,2.5):.2f}%; {np.percentile(boot_pct_model,97.5):.2f}%]', ax=ax)
sns.histplot(boot_pct_error, bins=45, stat='density', kde=True, color='#cb181d', alpha=0.55,
             label=f'Erro Experimental ($SSE/SST$): {pct_error_obs:.2f}% | Boot [{np.percentile(boot_pct_error,2.5):.2f}%; {np.percentile(boot_pct_error,97.5):.2f}%]', ax=ax)

ax.axvline(pct_model_obs, color='#08306b', ls='--', lw=2, label=f'Observado Modelo = {pct_model_obs:.2f}%')
ax.axvline(pct_error_obs, color='#67000d', ls='--', lw=2, label=f'Observado SSE = {pct_error_obs:.2f}%')

ax.set_xlabel('Percentual da Variação Total (% de $SST$)', fontsize=11)
ax.set_ylabel('Densidade Bootstrap ($B = 5000$)', fontsize=11)
ax.set_title('80. Distribuição Bootstrap ($B = 5000$): Modelo Explicado vs. Erro Experimental ($SSE$) — $r = 70$',
             fontsize=12.5, weight='bold', pad=15)
ax.legend(title='Partição da Variância ($SST$)', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)
plt.savefig(os.path.join(IMG_DIR, '80_alocacao_variacao_bootstrap_sse_vs_modelo.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 80_alocacao_variacao_bootstrap_sse_vs_modelo.png")
