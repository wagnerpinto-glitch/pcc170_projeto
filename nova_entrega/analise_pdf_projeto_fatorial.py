"""
Pipeline: Análise Prévia de Variáveis Contínuas e PDFs para Projeto Fatorial 2^k * r
População Alvo: Alunos da área STEM do ano Junior (N = 3.279)
Destino: /home/wagner/pcc170/nova_entrega

Fatores:
  - Fator A: Tempo de Estudo Tradicional (Traditional_Study_Hours)
  - Fator B: Nível de Utilização de IA (Weekly_GenAI_Hours)
  - Fator C: Nível de Ansiedade (Anxiety_Level_During_Exams)
Variável de Resposta:
  - Y: Ganho Acadêmico (GPA_Delta)

GUARDRAILS VISUAIS ESTATÍSTICOS:
1. Gráficos 100% individuais (1 figura isolada por arquivo).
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

# Filtrar STEM Junior
stem_junior = df[(df['Major_Category'] == 'STEM') & (df['Year_of_Study'] == 'Junior')].copy()
N = len(stem_junior)

# Variáveis do Projeto
variables = {
    'GPA_Delta': {
        'name': 'Delta GPA (Variável de Resposta Y)',
        'unit': 'Pontos de GPA',
        'color': '#2ca02c',
        'is_factor': False
    },
    'Traditional_Study_Hours': {
        'name': 'Tempo de Estudo Tradicional (Fator A)',
        'unit': 'Horas / Semana',
        'color': '#1f77b4',
        'is_factor': True
    },
    'Weekly_GenAI_Hours': {
        'name': 'Uso Semanal de GenAI (Fator B)',
        'unit': 'Horas / Semana',
        'color': '#ff7f0e',
        'is_factor': True
    },
    'Anxiety_Level_During_Exams': {
        'name': 'Nível de Ansiedade em Exames (Fator C)',
        'unit': 'Escala Ordinal Contínua (1 a 10)',
        'color': '#d62728',
        'is_factor': True
    }
}

pdf_analysis_results = {}

for col, info in variables.items():
    data = stem_junior[col].dropna()
    
    # Parâmetros Empíricos
    mean = float(data.mean())
    std = float(data.std())
    median = float(data.median())
    q1 = float(data.quantile(0.25))
    q3 = float(data.quantile(0.75))
    iqr = float(q3 - q1)
    skew = float(stats.skew(data))
    kurt = float(stats.kurtosis(data))
    mode_val = float(data.round(2).mode().iloc[0])
    
    # Ajuste Paramétrico (Normal)
    shapiro_test = stats.shapiro(data)
    ks_test_norm = stats.kstest(data, stats.norm(loc=mean, scale=std).cdf)
    
    # Ajuste Alternativo para variáveis assimétricas (LogNormal / Gamma para Horas)
    alt_fit = None
    if col in ['Weekly_GenAI_Hours', 'Traditional_Study_Hours']:
        # Adiciona pequeno offset para evitar zero
        data_pos = data + 0.01
        gamma_params = stats.gamma.fit(data_pos)
        ks_gamma = stats.kstest(data_pos, stats.gamma(*gamma_params).cdf)
        alt_fit = {
            'distribution': 'Gamma',
            'params': [float(p) for p in gamma_params],
            'ks_stat': float(ks_gamma.statistic),
            'ks_pvalue': float(ks_gamma.pvalue)
        }
        
    pdf_analysis_results[col] = {
        'variable_name': info['name'],
        'n_samples': int(len(data)),
        'mean': round(mean, 4),
        'std': round(std, 4),
        'median': round(median, 4),
        'mode': round(mode_val, 4),
        'q1': round(q1, 4),
        'q3': round(q3, 4),
        'iqr': round(iqr, 4),
        'min': round(float(data.min()), 4),
        'max': round(float(data.max()), 4),
        'skewness': round(skew, 4),
        'kurtosis': round(kurt, 4),
        'normality_tests': {
            'shapiro_wilk': {'stat': float(shapiro_test.statistic), 'p_value': float(shapiro_test.pvalue)},
            'kolmogorov_smirnov_norm': {'stat': float(ks_test_norm.statistic), 'p_value': float(ks_test_norm.pvalue)}
        },
        'alt_parametric_fit': alt_fit
    }

# Correlações entre Fatores e com a Variável de Resposta
cols_list = list(variables.keys())
corr_pearson = stem_junior[cols_list].corr(method='pearson').round(4).to_dict()
corr_spearman = stem_junior[cols_list].corr(method='spearman').round(4).to_dict()

# Estruturação para Projeto Fatorial 2^k * r
# Fatores: A (Estudo Tradicional), B (Horas GenAI), C (Ansiedade)
# Definindo níveis - (Baixo) e + (Alto) pela mediana
med_A = float(stem_junior['Traditional_Study_Hours'].median())
med_B = float(stem_junior['Weekly_GenAI_Hours'].median())
med_C = float(stem_junior['Anxiety_Level_During_Exams'].median())

stem_junior['A_Study'] = np.where(stem_junior['Traditional_Study_Hours'] >= med_A, '+', '-')
stem_junior['B_GenAI'] = np.where(stem_junior['Weekly_GenAI_Hours'] >= med_B, '+', '-')
stem_junior['C_Anxiety'] = np.where(stem_junior['Anxiety_Level_During_Exams'] >= med_C, '+', '-')

# Tabela das 8 combinações de tratamento (2^3)
treatments = stem_junior.groupby(['A_Study', 'B_GenAI', 'C_Anxiety'])['GPA_Delta'].agg(
    n_replicates='count',
    y_mean='mean',
    y_std='std',
    y_median='median'
).reset_index()

fatorial_2k_setup = {
    'factors': {
        'A': {'name': 'Traditional_Study_Hours', 'level_minus': f'< {med_A:.2f} h', 'level_plus': f'>= {med_A:.2f} h'},
        'B': {'name': 'Weekly_GenAI_Hours', 'level_minus': f'< {med_B:.2f} h', 'level_plus': f'>= {med_B:.2f} h'},
        'C': {'name': 'Anxiety_Level_During_Exams', 'level_minus': f'< {med_C:.1f}', 'level_plus': f'>= {med_C:.1f}'}
    },
    'response_variable': 'GPA_Delta',
    'total_treatments_2_pow_3': 8,
    'treatments_summary': treatments.to_dict(orient='records')
}

export_full = {
    'population': 'STEM Junior Students',
    'total_records': N,
    'pdf_analysis': pdf_analysis_results,
    'correlations': {
        'pearson': corr_pearson,
        'spearman': corr_spearman
    },
    'factorial_2k_r_design_setup': fatorial_2k_setup
}

with open(os.path.join(OUTPUT_DIR, 'analise_pdf_fatores_stem_junior.json'), 'w', encoding='utf-8') as f:
    json.dump(export_full, f, indent=2, ensure_ascii=False)

print("Estatísticas e configurações de PDF salvas em JSON.")

# ==============================================================================
# GERAÇÃO DE GRÁFICOS INDIVIDUAIS DE PDF COM GUARDRAILS ESTRITOS:
# 1. Cada gráfico 100% individual
# 2. Legendas 100% FORA da área útil do gráfico
# ==============================================================================
print("Iniciando geração de gráficos individuais de PDF...")

# GRÁFICO 21: PDF da Variável de Resposta (GPA_Delta)
fig, ax = plt.subplots(figsize=(9.5, 5.5))
data_y = stem_junior['GPA_Delta']
x_vals_y = np.linspace(data_y.min() - 0.2, data_y.max() + 0.2, 500)
kde_y = stats.gaussian_kde(data_y)
norm_y = stats.norm.pdf(x_vals_y, loc=data_y.mean(), scale=data_y.std())

sns.histplot(data_y, stat='density', bins=40, color='#2ca02c', alpha=0.35, ax=ax, label='Histograma Amostral (Densidade)')
ax.plot(x_vals_y, kde_y(x_vals_y), color='#1b7837', linewidth=2.5, label='PDF Estimada Não-Paramétrica (KDE)')
ax.plot(x_vals_y, norm_y, color='#762a83', linewidth=2, linestyle='--', label=f'PDF Teórica Normal (μ={data_y.mean():.3f}, σ={data_y.std():.3f})')
ax.axvline(data_y.mean(), color='#762a83', linestyle=':', label=f'Média ({data_y.mean():.3f})')
ax.axvline(data_y.median(), color='#1b7837', linestyle='-.', label=f'Mediana ({data_y.median():.3f})')

ax.set_title('21. Função de Densidade de Probabilidade (PDF): Delta GPA (Variável Y)', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Delta GPA (Pós - Pré)')
ax.set_ylabel('Densidade de Probabilidade $f(y)$')
ax.legend(title='Componentes da Distribuição', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)
plt.savefig(os.path.join(IMG_DIR, '21_pdf_resposta_delta_gpa.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 21_pdf_resposta_delta_gpa.png")

# GRÁFICO 22: PDF do Fator A (Traditional_Study_Hours)
fig, ax = plt.subplots(figsize=(9.5, 5.5))
data_a = stem_junior['Traditional_Study_Hours']
x_vals_a = np.linspace(0, data_a.max() + 5, 500)
kde_a = stats.gaussian_kde(data_a)
norm_a = stats.norm.pdf(x_vals_a, loc=data_a.mean(), scale=data_a.std())

sns.histplot(data_a, stat='density', bins=35, color='#1f77b4', alpha=0.35, ax=ax, label='Histograma Amostral (Densidade)')
ax.plot(x_vals_a, kde_a(x_vals_a), color='#08519c', linewidth=2.5, label='PDF Estimada Não-Paramétrica (KDE)')
ax.plot(x_vals_a, norm_a, color='#cb181d', linewidth=2, linestyle='--', label=f'PDF Normal (μ={data_a.mean():.2f}h, σ={data_a.std():.2f}h)')
ax.axvline(med_A, color='black', linestyle='-', linewidth=1.5, label=f'Corte Fatorial (Mediana = {med_A:.2f}h)')

ax.set_title('22. Função de Densidade (PDF): Horas de Estudo Tradicional (Fator A)', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Horas Semanais de Estudo Tradicional')
ax.set_ylabel('Densidade de Probabilidade $f(a)$')
ax.legend(title='Distribuição e Corte', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)
plt.savefig(os.path.join(IMG_DIR, '22_pdf_fator_a_estudo_tradicional.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 22_pdf_fator_a_estudo_tradicional.png")

# GRÁFICO 23: PDF do Fator B (Weekly_GenAI_Hours)
fig, ax = plt.subplots(figsize=(9.5, 5.5))
data_b = stem_junior['Weekly_GenAI_Hours']
x_vals_b = np.linspace(0, data_b.max() + 2, 500)
kde_b = stats.gaussian_kde(data_b)
norm_b = stats.norm.pdf(x_vals_b, loc=data_b.mean(), scale=data_b.std())

sns.histplot(data_b, stat='density', bins=40, color='#ff7f0e', alpha=0.35, ax=ax, label='Histograma Amostral (Densidade)')
ax.plot(x_vals_b, kde_b(x_vals_b), color='#d95f02', linewidth=2.5, label='PDF Estimada Não-Paramétrica (KDE)')
ax.plot(x_vals_b, norm_b, color='#7570b3', linewidth=2, linestyle='--', label=f'PDF Normal (μ={data_b.mean():.2f}h, σ={data_b.std():.2f}h)')
ax.axvline(med_B, color='black', linestyle='-', linewidth=1.5, label=f'Corte Fatorial (Mediana = {med_B:.2f}h)')

ax.set_title('23. Função de Densidade (PDF): Uso Semanal de GenAI (Fator B)', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Horas Semanais de GenAI')
ax.set_ylabel('Densidade de Probabilidade $f(b)$')
ax.legend(title='Distribuição e Corte', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)
plt.savefig(os.path.join(IMG_DIR, '23_pdf_fator_b_genai_horas.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 23_pdf_fator_b_genai_horas.png")

# GRÁFICO 24: PDF do Fator C (Anxiety_Level_During_Exams)
fig, ax = plt.subplots(figsize=(9.5, 5.5))
data_c = stem_junior['Anxiety_Level_During_Exams']
x_vals_c = np.linspace(1, 10, 500)
kde_c = stats.gaussian_kde(data_c)
norm_c = stats.norm.pdf(x_vals_c, loc=data_c.mean(), scale=data_c.std())

sns.histplot(data_c, discrete=True, stat='density', color='#d62728', alpha=0.35, ax=ax, label='Histograma de Frequências (Densidade)')
ax.plot(x_vals_c, kde_c(x_vals_c), color='#99000d', linewidth=2.5, label='PDF Estimada Contínua (KDE)')
ax.plot(x_vals_c, norm_c, color='#02818a', linewidth=2, linestyle='--', label=f'Ajuste Normal (μ={data_c.mean():.2f}, σ={data_c.std():.2f})')
ax.axvline(med_C, color='black', linestyle='-', linewidth=1.5, label=f'Corte Fatorial (Mediana = {med_C:.1f})')

ax.set_title('24. Função de Densidade (PDF): Nível de Ansiedade em Exames (Fator C)', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Nível de Ansiedade (Escala 1 a 10)')
ax.set_ylabel('Densidade de Probabilidade $f(c)$')
ax.set_xticks(range(1, 11))
ax.legend(title='Distribuição e Corte', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)
plt.savefig(os.path.join(IMG_DIR, '24_pdf_fator_c_ansiedade.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 24_pdf_fator_c_ansiedade.png")

# GRÁFICO 25: Bivariada / Densidade Conjunta (PDF 2D): Estudo Tradicional vs Delta GPA
fig, ax = plt.subplots(figsize=(9.5, 6))
sns.kdeplot(data=stem_junior, x='Traditional_Study_Hours', y='GPA_Delta', cmap='Blues', fill=True, levels=12, thresh=0.05, ax=ax)
sns.regplot(data=stem_junior.sample(500, random_state=42), x='Traditional_Study_Hours', y='GPA_Delta',
            scatter_kws={'alpha':0.25, 'color':'#2171b5', 's':20}, line_kws={'color':'red', 'linewidth':2, 'label':'Regressão Linear (r=+0.385)'}, ax=ax)
ax.set_title('25. Densidade Conjunta (PDF 2D): Estudo Tradicional (Fator A) vs Delta GPA (Y)', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Horas Semanais de Estudo Tradicional')
ax.set_ylabel('Delta GPA (Pós - Pré)')
ax.legend(title='Associação Linear', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)
plt.savefig(os.path.join(IMG_DIR, '25_densidade_conjunta_estudo_vs_delta_gpa.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 25_densidade_conjunta_estudo_vs_delta_gpa.png")

# GRÁFICO 26: Bivariada / Densidade Conjunta (PDF 2D): GenAI vs Delta GPA
fig, ax = plt.subplots(figsize=(9.5, 6))
sns.kdeplot(data=stem_junior, x='Weekly_GenAI_Hours', y='GPA_Delta', cmap='Oranges', fill=True, levels=12, thresh=0.05, ax=ax)
sns.regplot(data=stem_junior.sample(500, random_state=42), x='Weekly_GenAI_Hours', y='GPA_Delta',
            scatter_kws={'alpha':0.25, 'color':'#d94801', 's':20}, line_kws={'color':'blue', 'linewidth':2, 'label':'Regressão Linear (r=-0.062)'}, ax=ax)
ax.set_title('26. Densidade Conjunta (PDF 2D): GenAI (Fator B) vs Delta GPA (Y)', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Horas Semanais de GenAI')
ax.set_ylabel('Delta GPA (Pós - Pré)')
ax.legend(title='Associação Linear', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)
plt.savefig(os.path.join(IMG_DIR, '26_densidade_conjunta_genai_vs_delta_gpa.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 26_densidade_conjunta_genai_vs_delta_gpa.png")

# GRÁFICO 27: PDF Condicional de Delta GPA pelos Níveis do Fator A (Estudo Tradicional)
fig, ax = plt.subplots(figsize=(9.5, 5.5))
sns.kdeplot(data=stem_junior[stem_junior['A_Study']=='+']['GPA_Delta'], fill=True, color='#2ca02c', alpha=0.35,
            label=f'Nível Alto (+) >= {med_A:.1f}h (Média: {stem_junior[stem_junior["A_Study"]=="+"]["GPA_Delta"].mean():.3f})', ax=ax)
sns.kdeplot(data=stem_junior[stem_junior['A_Study']=='-']['GPA_Delta'], fill=True, color='#d62728', alpha=0.35,
            label=f'Nível Baixo (-) < {med_A:.1f}h (Média: {stem_junior[stem_junior["A_Study"]=="-"]["GPA_Delta"].mean():.3f})', ax=ax)
ax.axvline(0, color='gray', linestyle='--')
ax.set_title('27. PDF Condicional de Delta GPA pelo Fator A (Estudo Tradicional)', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Delta GPA')
ax.set_ylabel('Densidade Condicional $f(y|A)$')
ax.legend(title='Níveis do Fator A', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)
plt.savefig(os.path.join(IMG_DIR, '27_pdf_condicional_delta_gpa_por_fator_a.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 27_pdf_condicional_delta_gpa_por_fator_a.png")

# GRÁFICO 28: PDF Condicional de Delta GPA pelos 8 Tratamentos Fatoriais (2^3)
fig, ax = plt.subplots(figsize=(10.5, 6))
# Boxplot representativo dos 8 tratamentos
stem_junior['Tratamento_2k'] = 'A(' + stem_junior['A_Study'] + ') B(' + stem_junior['B_GenAI'] + ') C(' + stem_junior['C_Anxiety'] + ')'
order_treatments = sorted(stem_junior['Tratamento_2k'].unique())
sns.boxplot(data=stem_junior, x='Tratamento_2k', y='GPA_Delta', order=order_treatments, palette='Set3', ax=ax, showmeans=True,
            meanprops={"marker":"o", "markerfacecolor":"red", "markeredgecolor":"black", "markersize":"7"})
ax.axhline(0, color='gray', linestyle='--')
ax.set_title('28. Dispersão da Resposta Y nos 8 Tratamentos do Arranjo 2^3', fontsize=13, weight='bold', pad=15)
ax.set_xlabel('Tratamento Fatorial: A(Estudo) B(GenAI) C(Ansiedade)')
ax.set_ylabel('Delta GPA (Y)')
ax.tick_params(axis='x', rotation=30)
mean_patch = plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='red', markeredgecolor='black', markersize=7, label='Média de Y no Tratamento')
ax.legend(handles=[mean_patch], title='Marcador', bbox_to_anchor=(1.03, 1), loc='upper left', frameon=True)
plt.savefig(os.path.join(IMG_DIR, '28_boxplot_8_tratamentos_fatorial_2k.png'), dpi=300, bbox_inches='tight')
plt.close(fig)
print("Gerado: 28_boxplot_8_tratamentos_fatorial_2k.png")

print("Todos os gráficos e análises foram gerados com guardrails atendidos.")
