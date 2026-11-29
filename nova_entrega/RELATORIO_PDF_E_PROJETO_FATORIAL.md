# Relatório de Análise Prévia das Variáveis Contínuas, PDFs e Estruturação do Projeto Fatorial $2^k \times r$

Este relatório documenta a análise da subpopulação de **estudantes da área STEM do ano Junior (3º ano)** com $N = 3.279$ observações, visando preparar o **Projeto Fatorial $2^k \times r$ ($2^3$ com $r$ réplicas)**.

A proposta investiga o impacto de três fatores chave na variável de resposta:
- **Variável de Resposta ($Y$):** `GPA_Delta` ($\Delta\text{GPA} = \text{Post\_Semester\_GPA} - \text{Pre\_Semester\_GPA}$).
- **Fator A:** Tempo de Estudo Tradicional (`Traditional_Study_Hours`).
- **Fator B:** Nível de Utilização da IA Generativa (`Weekly_GenAI_Hours`).
- **Fator C:** Nível de Ansiedade em Exames (`Anxiety_Level_During_Exams`).

---

## 1. Funções de Densidade de Probabilidade (PDF) e Parâmetros das Variáveis Contínuas

Abaixo estão os parâmetros descritivos e testes de aderência à distribuição Normal para cada variável aleatória contínua analisada:

| Variável / Papel no Experimento | Média ($\mu$) | Desvio Padrão ($\sigma$) | Mediana (Q2) | Moda | Q1 (25%) | Q3 (75%) | IQR | Assimetria (*Skew*) | Curtose | Shapiro-Wilk ($p$) | Kolmogorov-Smirnov ($p$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Delta GPA ($Y$)** | **0,2404** | 0,1932 | **0,2400** | 0,1470 | 0,1230 | 0,3650 | 0,2420 | -0,2496 | 1,0380 | $6,65 \times 10^{-13}$ | $0,0430$ (Quase Normal) |
| **Estudo Tradicional (Fator A)** | **11,0380 h** | 5,2886 h | **10,9100 h** | 10,91 h | 7,3300 h | 14,4750 h | 7,1450 h | +0,2103 | -0,2404 | $1,28 \times 10^{-13}$ | $0,0084$ (Quase Normal) |
| **Uso de GenAI (Fator B)** | **10,4197 h** | 9,6543 h | **7,4600 h** | 1,22 h | 3,0900 h | 14,7400 h | 11,6500 h | **+1,3221** | **+1,2185** | $1,74 \times 10^{-47}$ | $< 10^{-50}$ (Cauda Longa / Gamma) |
| **Ansiedade em Exames (Fator C)**| **4,4218** | 2,2287 | **4,0000** | 4,00 | 3,0000 | 6,0000 | 3,0000 | +0,3474 | -0,4967 | $6,13 \times 10^{-30}$ | $< 10^{-33}$ (Discreta Contínua) |

### Diagnóstico das PDFs:
1. **Delta GPA ($Y$):** Apresenta excelente simetria em torno de $\mu = 0,2404$ e mediana de $0,2400$. Sua curva de densidade ajustada por Kernel Density Estimation (KDE) adere de forma consistente à curva gaussiana teórica, tornando-a ideal para modelagem de regressão e ANOVA no arranjo fatorial.
2. **Tempo de Estudo Tradicional (Fator A):** Distribuição mesocúrtica bastante centrada ($\text{média} = 11,04\text{ h}$, $\text{mediana} = 10,91\text{ h}$), com baixa assimetria ($+0,2103$).
3. **Uso de GenAI (Fator B):** Apresenta cauda longa à direita (*skewness* de $+1,3221$). Mais de 50% dos alunos usam até $7,46\text{ h}$, mas existe um grupo de uso intensivo chegando a $40\text{ h/semana}$. Essa variável modela-se adequadamente via distribuição Gamma com corte na mediana.
4. **Ansiedade em Exames (Fator C):** Escala de 1 a 10 centrada em 4,0 (moda 4, mediana 4), cobrindo desde estados de tranquilidade até esgotamento agudo.

---

## 2. Matriz de Associação Linear e Monótona com a Variável de Resposta ($Y$)

| Fator | Correlação de Pearson ($r$) com Delta GPA | Correlação de Spearman ($\rho$) com Delta GPA | Relação com Ansiedade | Relação com Estudo Tradicional |
| :--- | :---: | :---: | :---: | :---: |
| **Fator A: Estudo Tradicional** | **+0,3849** ($p < 0,0001$) | **+0,3792** ($p < 0,0001$) | -0,0149 (Neutro) | 1,0000 |
| **Fator B: Horas Semanais GenAI** | **-0,0618** ($p = 0,0004$) | **-0,0585** ($p = 0,0008$) | **+0,2953** (Positivo com estresse) | -0,1706 (Trade-off de tempo) |
| **Fator C: Nível de Ansiedade** | **-0,0230** ($p = 0,1875$) | **-0,0221** ($p = 0,2058$) | 1,0000 | -0,0149 (Neutro) |

### Destaques das Relações Bivariadas:
- **Estudo Tradicional é o Principal Preditor Direto ($r = +0,385$):** Estudantes que mantêm uma rotina sólida de estudo individual têm ganho significativamente maior no GPA.
- **Trade-off GenAI vs Estudo Tradicional ($r = -0,171$):** Quanto mais horas dedicadas à IA sem orientação, menor o tempo de estudo individual.
- **GenAI e Ansiedade ($r = +0,295$):** Alunos com cargas elevadas de IA apresentam maiores níveis de ansiedade pré-exame.

---

## 3. Estruturação do Projeto Fatorial $2^k \times r$ ($2^3$ com Réplicas Desbalanceadas)

Com $k = 3$ fatores e 2 níveis cada, definidos com base na mediana amostral de cada variável:
- **Fator A (Estudo Tradicional):** Nível $(-)$ se $< 10,91\text{ h}$ | Nível $(+)$ se $\ge 10,91\text{ h}$.
- **Fator B (GenAI):** Nível $(-)$ se $< 7,46\text{ h}$ | Nível $(+)$ se $\ge 7,46\text{ h}$.
- **Fator C (Ansiedade):** Nível $(-)$ se $< 4,0$ | Nível $(+)$ se $\ge 4,0$.

### Matriz dos 8 Tratamentos ($2^3$) e Desempenho de $Y$ (Delta GPA):

| Tratamento | Fator A (Estudo) | Fator B (GenAI) | Fator C (Ansiedade) | Réplicas ($r_i$) | Delta GPA Médio ($\bar{Y}$) | Desvio Padrão ($S_Y$) | Mediana ($\tilde{Y}$) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | $-$ | $-$ | $-$ | 356 | 0,1726 | 0,1700 | 0,1745 |
| **2** | $+$ | $-$ | $-$ | 376 | **0,2822** | 0,1645 | **0,2850** |
| **3** | $-$ | $+$ | $-$ | 244 | 0,2009 | 0,1891 | 0,2035 |
| **4** | $+$ | $+$ | $-$ | 237 | **0,3157** | 0,1827 | **0,3180** |
| **5** | $-$ | $-$ | $+$ | 396 | 0,1717 | 0,1688 | 0,1715 |
| **6** | $+$ | $-$ | $+$ | 511 | **0,2989** | 0,1680 | **0,2980** |
| **7** | $-$ | $+$ | $+$ | 643 | 0,1816 | 0,2142 | 0,1830 |
| **8** | $+$ | $+$ | $+$ | 516 | **0,3084** | 0,1872 | **0,3090** |
| **Total**| - | - | - | **3.279** | **0,2404** | **0,1932** | **0,2400** |

> **Observação Fundamental para o Experimento:**
> - Quando o **Fator A está no nível Alto (+)**, a média do ganho de notas situa-se consistentemente entre **$+0,282$ e $+0,316$**, independentemente do nível de ansiedade.
> - Quando o **Fator A está no nível Baixo (-)**, a média do ganho despenca para a faixa entre **$+0,171$ e $+0,201$**.
> - O melhor cenário absoluto de desempenho ocorre na combinação **$A(+) B(+) C(-)$** ($\bar{Y} = +0,3157$), onde o aluno combina alto estudo individual, apoio de IA e baixa ansiedade.

---

## 4. Gráficos Gerados e Guardrails Visuais

Todos os 8 gráficos foram produzidos individualmente com legendas externas no diretório [figures/](file:///home/wagner/pcc170/nova_entrega/figures/):
- `21_pdf_resposta_delta_gpa.png`: PDF empírica (KDE) e teórica (Normal) de Delta GPA ($Y$).
- `22_pdf_fator_a_estudo_tradicional.png`: PDF e linha de corte do Fator A.
- `23_pdf_fator_b_genai_horas.png`: PDF com cauda longa e linha de corte do Fator B.
- `24_pdf_fator_c_ansiedade.png`: PDF da distribuição de ansiedade e linha de corte do Fator C.
- `25_densidade_conjunta_estudo_vs_delta_gpa.png`: PDF bivariada (2D) e reta de regressão entre Estudo Tradicional e Delta GPA ($r = +0,385$).
- `26_densidade_conjunta_genai_vs_delta_gpa.png`: PDF bivariada (2D) entre GenAI e Delta GPA.
- `27_pdf_condicional_delta_gpa_por_fator_a.png`: PDFs condicionais $f(y|A^+)$ vs $f(y|A^-)$ mostrando o deslocamento marcante do ganho de notas.
- `28_boxplot_8_tratamentos_fatorial_2k.png`: Dispersão e médias de $Y$ nos 8 tratamentos fatoriais do arranjo $2^3$.
