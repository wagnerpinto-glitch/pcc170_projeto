"""
Script: Estratificação do Delta GPA por Área de Estudo e Ano Letivo
Dataset: ai_student_impact_dataset.csv
Destino: /home/wagner/pcc170/nova_entrega

Métricas calculadas:
- Contagem, Média, Desvio Padrão
- Moda (arredondada a 3 casas decimais)
- Mediana (Q2)
- Q1 (25%), Q3 (75%), IQR (Intervalo Interquartil)
- Mínimo, Máximo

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

def calc_detailed_stats(series):
    s_clean = series.dropna()
    mode_val = float(s_clean.round(3).mode().iloc[0]) if not s_clean.empty else np.nan
    q1 = float(s_clean.quantile(0.25))
    median = float(s_clean.median())
    q3 = float(s_clean.quantile(0.75))
    return {
        'count': int(len(s_clean)),
        'mean': round(float(s_clean.mean()), 4),
        'std': round(float(s_clean.std()), 4),
        'mode': round(mode_val, 4),
        'min': round(float(s_clean.min()), 4),
        'q1_25': round(q1, 4),
        'median_q2': round(median, 4),
        'q3_75': round(q3, 4),
        'iqr': round(q3 - q1, 4),
        'max': round(float(s_clean.max()), 4),
        'skewness': round(float(stats.skew(s_clean)), 4),
        'kurtosis': round(float(stats.kurtosis(s_clean)), 4)
    }

# 1. Estratificação por Major_Category (Área)
stats_by_major = {}
for major, grp in df.groupby('Major_Category'):
    stats_by_major[major] = calc_detailed_stats(grp['GPA_Delta'])

# 2. Estratificação por Year_of_Study (Ano de Estudo)
year_order = ['Freshman', 'Sophomore', 'Junior', 'Senior', 'Graduate']
stats_by_year = {}
for year in year_order:
    grp = df[df['Year_of_Study'] == year]
    stats_by_year[year] = calc_detailed_stats(grp['GPA_Delta'])

# 3. Estratificação Cruzada (Área x Ano)
stats_cross = {}
for (major, year), grp in df.groupby(['Major_Category', 'Year_of_Study']):
    key = f"{major}___{year}"
    stats_cross[key] = {
        'major': major,
        'year': year,
        **calc_detailed_stats(grp['GPA_Delta'])
    }

# Exportar resultados em JSON estruturado
estratificacao_export = {
    'by_major': stats_by_major,
    'by_year': stats_by_year,
    'cross_major_year': stats_cross
}

json_path = os.path.join(OUTPUT_DIR, 'estratificacao_delta_gpa.json')
with open(json_path, 'w', encoding='utf-8') as f:
    json.dump(estratificacao_export, f, indent=2, ensure_ascii=False)

print(f"Estatísticas salvas em {json_path}")

# Exportar também em formato tabular CSV para facilidade de auditoria
df_major = pd.DataFrame(stats_by_major).T
df_major.index.name = 'Major_Category'
df_major.to_csv(os.path.join(OUTPUT_DIR, 'tabela_delta_gpa_por_area.csv'))

df_year = pd.DataFrame(stats_by_year).T
df_year.index.name = 'Year_of_Study'
df_year.to_csv(os.path.join(OUTPUT_DIR, 'tabela_delta_gpa_por_ano.csv'))

df_cross = pd.DataFrame(list(stats_cross.values()))
df_cross.to_csv(os.path.join(OUTPUT_DIR, 'tabela_delta_gpa_cruzada_area_ano.csv'), index=False)

# ==============================================================================
# GERAÇÃO DE NOVOS GRÁFICOS INDIVIDUAIS COM GUARDRAILS
# Guardrail 1: Cada gráfico em seu próprio arquivo individual
# Guardrail 2: Legendas 100% FORA da área gráfica útil
# ==============================================================================
print("Gerando gráficos de estratificação com guardrails...")

# Gráfico 11: Boxplot e Quartis do Delta GPA por Área de Estudo
fig, ax = plt.subplots(figsize=(9, 5.5))
major_order = ['Arts', 'Business', 'Humanities', 'Medical', 'STEM']
major_palette = {'Arts': '#1f77b4', 'Business': '#ff7f0e', 'Humanities': '#2ca02c', 'Medical': '#d62728', 'STEM': '#9467bd'}
sns.boxplot(data=df, x='Major_Category', y='GPA_Delta', order=major_order,
            palette=major_palette, ax=ax, showmeans=True,
            meanprops={"marker":"o", "markerfacecolor":"white", "markeredgecolor":"black", "markersize":"8"})
ax.axhline(0, color='gray', linestyle='--', linewidth=1)
ax.set_title('11. Estratificação de Delta GPA por Área de Estudo', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Área de Estudo (Major Category)')
ax.set_ylabel('Delta GPA (Pós - Pré)')

major_patches = [mpatches.Patch(color=col, label=m) for m, col in major_palette.items()]
mean_marker = plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='white', markeredgecolor='black', markersize=8, label='Média (Círculo Branco)')
ax.legend(handles=major_patches + [mean_marker], title='Áreas / Referência', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)

plt.savefig(os.path.join(IMG_DIR, '11_delta_gpa_estratificado_area.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 11_delta_gpa_estratificado_area.png")

# Gráfico 12: Boxplot e Quartis do Delta GPA por Ano de Estudo
fig, ax = plt.subplots(figsize=(9, 5.5))
year_palette = {'Freshman': '#8dd3c7', 'Sophomore': '#ffffb3', 'Junior': '#bebada', 'Senior': '#fb8072', 'Graduate': '#80b1d3'}
sns.boxplot(data=df, x='Year_of_Study', y='GPA_Delta', order=year_order,
            palette=year_palette, ax=ax, showmeans=True,
            meanprops={"marker":"o", "markerfacecolor":"black", "markeredgecolor":"white", "markersize":"8"})
ax.axhline(0, color='gray', linestyle='--', linewidth=1)
ax.set_title('12. Estratificação de Delta GPA por Ano de Estudo (Progressão)', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Ano de Estudo')
ax.set_ylabel('Delta GPA (Pós - Pré)')

year_patches = [mpatches.Patch(color=col, label=y) for y, col in year_palette.items()]
mean_marker_yr = plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='black', markeredgecolor='white', markersize=8, label='Média (Círculo Preto)')
ax.legend(handles=year_patches + [mean_marker_yr], title='Ano Letivo', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)

plt.savefig(os.path.join(IMG_DIR, '12_delta_gpa_estratificado_ano.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 12_delta_gpa_estratificado_ano.png")

# Gráfico 13: Comparativo de Médias e Medianas do Delta GPA por Ano
fig, ax = plt.subplots(figsize=(9.5, 5.5))
plot_df_yr = pd.DataFrame({
    'Ano': year_order,
    'Média': [stats_by_year[y]['mean'] for y in year_order],
    'Mediana (Q2)': [stats_by_year[y]['median_q2'] for y in year_order],
    'Moda': [stats_by_year[y]['mode'] for y in year_order]
})
plot_df_melted = plot_df_yr.melt(id_vars='Ano', var_name='Estatística', value_name='Valor_Delta_GPA')
sns.barplot(data=plot_df_melted, x='Ano', y='Valor_Delta_GPA', hue='Estatística', palette='Set1', ax=ax)
ax.set_title('13. Comparação de Média, Mediana e Moda por Ano de Estudo', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Ano de Estudo')
ax.set_ylabel('Delta GPA')
ax.legend(title='Estatística', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)

plt.savefig(os.path.join(IMG_DIR, '13_comparativo_media_mediana_moda_ano.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 13_comparativo_media_mediana_moda_ano.png")

# Gráfico 14: Heatmap Cruzado da Média do Delta GPA (Área x Ano)
fig, ax = plt.subplots(figsize=(9, 6))
cross_pivot_mean = df.pivot_table(index='Major_Category', columns='Year_of_Study', values='GPA_Delta', aggfunc='mean')[year_order]
sns.heatmap(cross_pivot_mean, annot=True, fmt='.3f', cmap='YlGnBu', cbar_kws={'label': 'Delta GPA Médio', 'shrink': 0.8}, ax=ax)
ax.set_title('14. Mapa Térmico: Delta GPA Médio Cruzado (Área vs Ano)', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Ano de Estudo')
ax.set_ylabel('Área de Estudo')
plt.savefig(os.path.join(IMG_DIR, '14_heatmap_cruzado_area_ano_mean.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 14_heatmap_cruzado_area_ano_mean.png")

# Gráfico 15: Dispersão e Intervalo Interquartil (IQR) Cruzado (Área x Ano)
fig, ax = plt.subplots(figsize=(10.5, 6))
sns.barplot(data=df, x='Year_of_Study', y='GPA_Delta', hue='Major_Category', order=year_order,
            palette='tab10', ax=ax, errorbar=('pi', 50)) # 50% de intervalo central = IQR
ax.set_title('15. Ganho Acadêmico Cruzado (Mediana e IQR) por Ano e Área', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Ano de Estudo')
ax.set_ylabel('Delta GPA Médio')
ax.legend(title='Área de Estudo', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)

plt.savefig(os.path.join(IMG_DIR, '15_delta_gpa_cruzado_barras_ano_area.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 15_delta_gpa_cruzado_barras_ano_area.png")

print("Todos os novos gráficos e tabelas foram gerados com sucesso.")
