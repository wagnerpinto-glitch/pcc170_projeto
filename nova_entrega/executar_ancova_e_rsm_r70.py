"""
Script: Reavaliação Experimental via ANCOVA e Superfície de Resposta (RSM) — r = 70 (N = 560)
Objetivo: Avaliar a redução do Erro Experimental (SSE / MS_erro) e reavaliar os efeitos
          de Estudo Tradicional (A), Uso de GenAI (B) e Ansiedade (C) por meio de:
          1) Fatorial 2^3 Baseline (dicotomizado na mediana)
          2) ANCOVA-1 (covariável estritamente pré-tratamento: Pre_Semester_GPA)
          3) ANCOVA-2 (covariáveis estendidas: Pre_Semester_GPA, Skill_Retention_Score,
             Tool_Diversity, Perceived_AI_Dependency)
          4) Regressão Contínua + Superfície de Resposta Quadrática (RSM de 2ª ordem)
Destino: /home/wagner/pcc170/nova_entrega

GUARDRAILS VISUAIS:
1. Gráficos 100% individuais (1 figura isolada por arquivo).
2. Legendas sempre posicionadas FORA da área dos gráficos (bbox_to_anchor externo).
3. Rótulos, estatísticas e p-valores 100% dinâmicos.
"""

import os
import json
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy.optimize import minimize
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.patheffects as patheffects
import seaborn as sns
from layout_figuras_r70 import rotulos_barras_ajustados, margem_ponto, afastar_rotulos_contorno

os.environ['MPLCONFIGDIR'] = '/tmp/mplconfig'
os.makedirs('/tmp/mplconfig', exist_ok=True)
sns.set_theme(style='whitegrid', font_scale=1.05)

OUTPUT_DIR = '/home/wagner/pcc170/nova_entrega'
IMG_DIR = os.path.join(OUTPUT_DIR, 'figures')
os.makedirs(IMG_DIR, exist_ok=True)

# ── 1. Carregar amostra r = 70 (N = 560) ─────────────────────────────────────
df = pd.read_csv(os.path.join(OUTPUT_DIR, 'amostra_experimental_560_alunos.csv')).copy()
# Evitar conflito de nome com função C() do patsy
df = df.rename(columns={'C': 'F_C'})

# Centralizar covariáveis para preservar interpretação dos efeitos na média
for col in ['Pre_Semester_GPA', 'Skill_Retention_Score', 'Tool_Diversity', 'Perceived_AI_Dependency']:
    df[f'{col}_c'] = df[col] - df[col].mean()

# Centralizar fatores contínuos para RSM (em unidades originais)
mean_study = float(df['Traditional_Study_Hours'].mean())
mean_genai = float(df['Weekly_GenAI_Hours'].mean())
mean_anx = float(df['Anxiety_Level_During_Exams'].mean())

df['xA'] = df['Traditional_Study_Hours'] - mean_study
df['xB'] = df['Weekly_GenAI_Hours'] - mean_genai
df['xC'] = df['Anxiety_Level_During_Exams'] - mean_anx

# ── 2. Ajustar os 4 Modelos ──────────────────────────────────────────────────
m_fact = smf.ols('GPA_Delta ~ A * B * F_C', data=df).fit()
m_anc1 = smf.ols('GPA_Delta ~ A * B * F_C + Pre_Semester_GPA_c', data=df).fit()
m_anc2 = smf.ols(
    'GPA_Delta ~ A * B * F_C + Pre_Semester_GPA_c + Skill_Retention_Score_c + Tool_Diversity_c + Perceived_AI_Dependency_c',
    data=df
).fit()
m_rsm_lin = smf.ols('GPA_Delta ~ xA * xB * xC', data=df).fit()
m_rsm_quad = smf.ols(
    'GPA_Delta ~ xA + xB + xC + I(xA**2) + I(xB**2) + I(xC**2) + xA:xB + xA:xC + xB:xC',
    data=df
).fit()

def model_metrics(name, m):
    sse = float(m.ssr)
    sst = float(m.centered_tss)
    return {
        'Modelo': name,
        'GL_Modelo': int(m.df_model),
        'GL_Erro': int(m.df_resid),
        'SS_Modelo': round(sst - sse, 6),
        'SSE': round(sse, 6),
        'SST': round(sst, 6),
        'MS_Erro': round(float(m.mse_resid), 6),
        'RMSE': round(float(np.sqrt(m.mse_resid)), 4),
        'R2_Pct': round(float(m.rsquared * 100.0), 2),
        'R2_Aj_Pct': round(float(m.rsquared_adj * 100.0), 2),
        'SSE_Pct': round(float((sse / sst) * 100.0), 2),
        'F_Global': round(float(m.fvalue), 4),
        'p_Global': float(m.f_pvalue),
        'AIC': round(float(m.aic), 2),
        'BIC': round(float(m.bic), 2),
    }

models_summary = [
    model_metrics('1. Fatorial 2^3 (Baseline)', m_fact),
    model_metrics('2. ANCOVA-1 (+ Pre_GPA)', m_anc1),
    model_metrics('3. ANCOVA-2 (+ 4 Covariáveis)', m_anc2),
    model_metrics('4. Contínuo Linear + Interações', m_rsm_lin),
    model_metrics('5. RSM Quadrática (2ª Ordem)', m_rsm_quad),
]

df_models = pd.DataFrame(models_summary)
df_models.to_csv(os.path.join(OUTPUT_DIR, 'tabela_comparacao_modelos_ancova_rsm_r70.csv'), index=False)

print("=== COMPARAÇÃO GLOBAL DOS MODELOS (N = 560) ===")
for row in models_summary:
    print(f"{row['Modelo']:32s} | R2={row['R2_Pct']:5.2f}% (Aj={row['R2_Aj_Pct']:5.2f}%) | SSE={row['SSE_Pct']:5.2f}% | "
          f"MSE={row['MS_Erro']:.6f} | AIC={row['AIC']:7.2f} | F={row['F_Global']:6.2f} (p={row['p_Global']:.2e})")

# ── 3. Comparar Efeitos Fatoriais (2 * beta) entre Baseline, ANCOVA-1 e ANCOVA-2
term_map = [
    ('A', 'A (Estudo Tradicional)'),
    ('B', 'B (Uso de GenAI)'),
    ('A:B', 'AB (Estudo x GenAI)'),
    ('F_C', 'C (Ansiedade)'),
    ('A:F_C', 'AC (Estudo x Ansiedade)'),
    ('B:F_C', 'BC (GenAI x Ansiedade)'),
    ('A:B:F_C', 'ABC (Interação Tríplice)')
]

effects_comp = []
for key, label in term_map:
    # Em codificação -1/+1, o efeito fatorial = 2 * coeficiente OLS
    e_f = float(2.0 * m_fact.params[key])
    se_f = float(2.0 * m_fact.bse[key])
    p_f = float(m_fact.pvalues[key])

    e_a1 = float(2.0 * m_anc1.params[key])
    se_a1 = float(2.0 * m_anc1.bse[key])
    p_a1 = float(m_anc1.pvalues[key])

    e_a2 = float(2.0 * m_anc2.params[key])
    se_a2 = float(2.0 * m_anc2.bse[key])
    p_a2 = float(m_anc2.pvalues[key])

    effects_comp.append({
        'Fonte': label,
        'Efeito_Fatorial': round(e_f, 4), 'SE_Fatorial': round(se_f, 4), 'p_Fatorial': round(p_f, 6),
        'Efeito_ANCOVA1': round(e_a1, 4), 'SE_ANCOVA1': round(se_a1, 4), 'p_ANCOVA1': round(p_a1, 6),
        'Efeito_ANCOVA2': round(e_a2, 4), 'SE_ANCOVA2': round(se_a2, 4), 'p_ANCOVA2': round(p_a2, 6),
    })

df_eff_comp = pd.DataFrame(effects_comp)
df_eff_comp.to_csv(os.path.join(OUTPUT_DIR, 'tabela_efeitos_fatorial_vs_ancova_r70.csv'), index=False)

print("\n=== EFEITOS FATORIAIS: BASELINE vs ANCOVA-1 vs ANCOVA-2 ===")
for r_e in effects_comp:
    print(f"{r_e['Fonte']:26s} | Base: {r_e['Efeito_Fatorial']:+.4f} (p={r_e['p_Fatorial']:.4f}) | "
          f"ANC1: {r_e['Efeito_ANCOVA1']:+.4f} (p={r_e['p_ANCOVA1']:.4f}) | "
          f"ANC2: {r_e['Efeito_ANCOVA2']:+.4f} (p={r_e['p_ANCOVA2']:.4f})")

# Covariáveis na ANCOVA-2
cov_rows = []
for cov_col in ['Pre_Semester_GPA_c', 'Skill_Retention_Score_c', 'Tool_Diversity_c', 'Perceived_AI_Dependency_c']:
    cov_rows.append({
        'Covariavel': cov_col.replace('_c', ''),
        'Beta': round(float(m_anc2.params[cov_col]), 5),
        'SE': round(float(m_anc2.bse[cov_col]), 5),
        't': round(float(m_anc2.tvalues[cov_col]), 4),
        'p_valor': float(m_anc2.pvalues[cov_col])
    })

# ── 4. Coeficientes da RSM Quadrática e Ponto Ótimo no Domínio P5–P95 ────────
rsm_terms = []
for k_term in m_rsm_quad.params.index:
    rsm_terms.append({
        'Termo': k_term,
        'Coeficiente': round(float(m_rsm_quad.params[k_term]), 6),
        'SE': round(float(m_rsm_quad.bse[k_term]), 6),
        't': round(float(m_rsm_quad.tvalues[k_term]), 4),
        'p_valor': float(m_rsm_quad.pvalues[k_term]),
        'Significativo': 'Sim' if m_rsm_quad.pvalues[k_term] < 0.05 else 'Não'
    })

df_rsm = pd.DataFrame(rsm_terms)
df_rsm.to_csv(os.path.join(OUTPUT_DIR, 'tabela_rsm_quadratica_r70.csv'), index=False)

print("\n=== COEFICIENTES RSM QUADRÁTICA (2ª ORDEM) ===")
for rt in rsm_terms:
    print(f"{rt['Termo']:14s} | beta={rt['Coeficiente']:+.6f} | t={rt['t']:+7.3f} | p={rt['p_valor']:.4f} | Sig={rt['Significativo']}")

# Otimização dentro do domínio observado [P5, P95]
b_rsm = m_rsm_quad.params
def pred_rsm(v):
    xa, xb, xc = v
    return (
        b_rsm['Intercept']
        + b_rsm['xA'] * xa + b_rsm['xB'] * xb + b_rsm['xC'] * xc
        + b_rsm['I(xA ** 2)'] * (xa**2) + b_rsm['I(xB ** 2)'] * (xb**2) + b_rsm['I(xC ** 2)'] * (xc**2)
        + b_rsm['xA:xB'] * xa * xb + b_rsm['xA:xC'] * xa * xc + b_rsm['xB:xC'] * xb * xc
    )

bounds_xa = (float(np.percentile(df['xA'], 5)), float(np.percentile(df['xA'], 95)))
bounds_xb = (float(np.percentile(df['xB'], 5)), float(np.percentile(df['xB'], 95)))
bounds_xc = (float(np.percentile(df['xC'], 5)), float(np.percentile(df['xC'], 95)))

opt_res = minimize(lambda v: -pred_rsm(v), x0=[0.0, 0.0, 0.0], bounds=[bounds_xa, bounds_xb, bounds_xc])
opt_study = float(opt_res.x[0] + mean_study)
opt_genai = float(opt_res.x[1] + mean_genai)
opt_anx = float(opt_res.x[2] + mean_anx)
opt_gpa_delta = float(-opt_res.fun)

print(f"\nPonto Ótimo RSM (domínio P5-P95): Estudo={opt_study:.2f}h, GenAI={opt_genai:.2f}h, Ansiedade={opt_anx:.2f} -> Delta GPA previsto = {opt_gpa_delta:+.4f}")

results_json = {
    'amostra': 'r=70 (N=560)',
    'medias_centragem_rsm': {
        'Traditional_Study_Hours': round(mean_study, 4),
        'Weekly_GenAI_Hours': round(mean_genai, 4),
        'Anxiety_Level_During_Exams': round(mean_anx, 4)
    },
    'comparacao_modelos': models_summary,
    'efeitos_fatorial_vs_ancova': effects_comp,
    'covariaveis_ancova2': cov_rows,
    'rsm_quadratica_coeficientes': rsm_terms,
    'rsm_ponto_otimo_p5_p95': {
        'Traditional_Study_Hours': round(opt_study, 2),
        'Weekly_GenAI_Hours': round(opt_genai, 2),
        'Anxiety_Level_During_Exams': round(opt_anx, 2),
        'Delta_GPA_Previsto': round(opt_gpa_delta, 4)
    }
}
with open(os.path.join(OUTPUT_DIR, 'ancova_e_rsm_r70_resultados.json'), 'w', encoding='utf-8') as f:
    json.dump(results_json, f, indent=2, ensure_ascii=False)

# ── 5. GRÁFICOS INDIVIDUAIS COM GUARDRAILS ───────────────────────────────────
# GRÁFICO 81: R² vs Erro Experimental (SSE %) entre os 5 Modelos
fig, ax = plt.subplots(figsize=(10.5, 5.8))
y_m = np.arange(len(df_models))[::-1]
barras_r2 = ax.barh(y_m, df_models['R2_Pct'], color='#2171b5', edgecolor='black', height=0.55, label='Variância Explicada ($R^2$ %)')
barras_sse = ax.barh(y_m, df_models['SSE_Pct'], left=df_models['R2_Pct'], color='#fcbba1', edgecolor='black', height=0.55, label='Erro Experimental ($SSE$ %)')

ax.set_yticks(y_m)
ax.set_yticklabels(df_models['Modelo'], fontsize=10)
ax.set_xlim(0, 100)
rotulos_barras_ajustados(ax, barras_r2, [f"{v:.1f}%" for v in df_models['R2_Pct']], 'white')
rotulos_barras_ajustados(ax, barras_sse,
                         [f"SSE: {r['SSE_Pct']:.1f}% ($MS_{{erro}}={r['MS_Erro']:.4f}$)" for _, r in df_models.iterrows()],
                         '#67000d')
ax.set_xlabel('Percentual da Variação Total (% de $SST$)', fontsize=11)
ax.set_title('81. Redução do Erro Experimental ($SSE$): Fatorial $2^3$ vs. ANCOVA vs. RSM ($r = 70$)',
             fontsize=12.5, weight='bold', pad=15)
ax.legend(title='Partição de $SST$', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)
plt.savefig(os.path.join(IMG_DIR, '81_comparativo_r2_mse_fatorial_ancova_rsm.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 81_comparativo_r2_mse_fatorial_ancova_rsm.png")

# GRÁFICO 82: Efeitos Fatoriais e IC 95% — Baseline vs ANCOVA-1 vs ANCOVA-2
fig, ax = plt.subplots(figsize=(11, 6.2))
y_e = np.arange(len(df_eff_comp))[::-1]
t_crit_b = 1.9643
t_crit_a1 = 1.9643
t_crit_a2 = 1.9643

ax.errorbar(df_eff_comp['Efeito_Fatorial'], y_e + 0.22, xerr=t_crit_b * df_eff_comp['SE_Fatorial'],
            fmt='o', color='#7f7f7f', ecolor='#7f7f7f', capsize=4, ms=6.5, lw=1.8, label='Fatorial 2^3 Baseline')
ax.errorbar(df_eff_comp['Efeito_ANCOVA1'], y_e, xerr=t_crit_a1 * df_eff_comp['SE_ANCOVA1'],
            fmt='s', color='#1f77b4', ecolor='#1f77b4', capsize=4, ms=6.5, lw=1.8, label='ANCOVA-1 (+ Pre_GPA)')
ax.errorbar(df_eff_comp['Efeito_ANCOVA2'], y_e - 0.22, xerr=t_crit_a2 * df_eff_comp['SE_ANCOVA2'],
            fmt='^', color='#2ca02c', ecolor='#2ca02c', capsize=4, ms=6.5, lw=1.8, label='ANCOVA-2 (+ 4 Covariáveis)')

ax.axvline(0, color='#cb181d', ls='--', lw=1.4, label='Efeito Nulo (0)')
ax.set_yticks(y_e)
ax.set_yticklabels(df_eff_comp['Fonte'], fontsize=10)
ax.set_xlabel('Efeito Fatorial Estimado no $\\Delta$GPA com IC 95%', fontsize=11)
ax.set_title('82. Estabilidade dos Efeitos após Controle de Covariáveis (ANCOVA, $r = 70$)',
             fontsize=12.5, weight='bold', pad=15)
ax.legend(title='Modelo', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)
plt.savefig(os.path.join(IMG_DIR, '82_ancova_efeitos_ajustados_vs_fatorial.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 82_ancova_efeitos_ajustados_vs_fatorial.png")

# GRÁFICO 83: Superfície de Resposta Contorno (Estudo vs GenAI, Ansiedade na mediana)
s_grid = np.linspace(df['Traditional_Study_Hours'].quantile(0.05), df['Traditional_Study_Hours'].quantile(0.95), 60)
g_grid = np.linspace(df['Weekly_GenAI_Hours'].quantile(0.05), df['Weekly_GenAI_Hours'].quantile(0.95), 60)
SS_g, GG_g = np.meshgrid(s_grid, g_grid)
xc_med = float(df['Anxiety_Level_During_Exams'].median()) - mean_anx

Z_pred = np.zeros_like(SS_g)
for i in range(SS_g.shape[0]):
    for j in range(SS_g.shape[1]):
        Z_pred[i, j] = pred_rsm([SS_g[i, j] - mean_study, GG_g[i, j] - mean_genai, xc_med])

fig, ax = plt.subplots(figsize=(9.5, 6.8))
levels = np.linspace(Z_pred.min(), Z_pred.max(), 13)
cf = ax.contourf(SS_g, GG_g, Z_pred, levels=levels, cmap='viridis_r')
cs = ax.contour(SS_g, GG_g, Z_pred, levels=10, colors='black', linewidths=0.7, alpha=0.6)
rotulos_contorno = ax.clabel(cs, inline=True, fontsize=8, fmt='%.3f')
for rotulo in rotulos_contorno:
    rotulo.set_path_effects([patheffects.withStroke(linewidth=2.5, foreground='white')])
cbar = plt.colorbar(cf, ax=ax, ticks=levels[::2], format='%.3f')
cbar.set_label('$\\Delta$GPA Previsto (RSM Quadrática)', fontsize=10.5)

ax.scatter(opt_study, opt_genai, color='#d62728', s=140, marker='*', edgecolors='black', zorder=6,
           label=f'Ótimo P5–P95 ({opt_study:.1f}h Estudo, {opt_genai:.1f}h GenAI → {opt_gpa_delta:+.3f})')
margem_ponto(ax, opt_study, opt_genai)
afastar_rotulos_contorno(ax, rotulos_contorno, opt_study, opt_genai, 140)
ax.axvline(df['Traditional_Study_Hours'].median(), color='white', ls='--', lw=1.2, alpha=0.8, label='Mediana Estudo (10,91h)')
ax.axhline(df['Weekly_GenAI_Hours'].median(), color='white', ls=':', lw=1.2, alpha=0.8, label='Mediana GenAI (7,46h)')

ax.set_xlabel('Horas Semanais de Estudo Tradicional', fontsize=11)
ax.set_ylabel('Horas Semanais de Uso de GenAI', fontsize=11)
ax.set_title('83. Superfície de Resposta (RSM): Contorno $\\Delta$GPA — Estudo vs. GenAI ($r = 70$)',
             fontsize=12.5, weight='bold', pad=15)
ax.legend(title='Referências', bbox_to_anchor=(1.18, 1), loc='upper left', frameon=True)
plt.savefig(os.path.join(IMG_DIR, '83_rsm_superficie_contorno_estudo_vs_genai.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 83_rsm_superficie_contorno_estudo_vs_genai.png")

# GRÁFICO 84: Curva Marginal RSM para Estudo Tradicional com IC 95%
study_seq = np.linspace(df['Traditional_Study_Hours'].quantile(0.02), df['Traditional_Study_Hours'].quantile(0.98), 80)
pred_df = pd.DataFrame({
    'xA': study_seq - mean_study,
    'xB': np.zeros_like(study_seq),
    'xC': np.zeros_like(study_seq)
})
pred_summary = m_rsm_quad.get_prediction(pred_df).summary_frame(alpha=0.05)

fig, ax = plt.subplots(figsize=(10, 5.5))
ax.plot(study_seq, pred_summary['mean'], color='#2171b5', lw=2.5, label='Curva RSM Quadrática (Estudo Tradicional)')
ax.fill_between(study_seq, pred_summary['mean_ci_lower'], pred_summary['mean_ci_upper'],
                color='#9ecae1', alpha=0.45, label='Banda de Confiança 95%')
ax.axvline(df['Traditional_Study_Hours'].median(), color='#cb181d', ls='--', lw=1.5, label='Corte Mediano do Fatorial 2^3 (10,91h)')

ax.set_xlabel('Horas Semanais de Estudo Tradicional', fontsize=11)
ax.set_ylabel('$\\Delta$GPA Previsto (GenAI e Ansiedade na Média)', fontsize=11)
ax.set_title('84. Efeito Contínuo e Curvatura (RSM) do Estudo Tradicional no $\\Delta$GPA ($r = 70$)',
             fontsize=12.5, weight='bold', pad=15)
ax.legend(title='RSM (2ª Ordem)', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)
plt.savefig(os.path.join(IMG_DIR, '84_rsm_curva_marginal_estudo.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 84_rsm_curva_marginal_estudo.png")

print("Script ANCOVA e RSM concluído com sucesso.")
