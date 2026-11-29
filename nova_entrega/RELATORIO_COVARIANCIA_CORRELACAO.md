# Relatório Analítico: Matriz de Covariância e Coeficientes de Correlação com a Variável Resposta

Este documento apresenta a análise de **Covariância Amostral ($Cov$)**, **Correlação Linear de Pearson ($r$)**, **Correlação Monótona de Spearman ($\rho$)**, **Correlação Parcial ($r_{\text{parcial}}$)** e testes de significância estatística ($t$-test com intervalos de confiança de 95%) entre os três fatores do experimento e a variável de resposta na subpopulação de **estudantes STEM Junior ($N = 3.279$)**.

---

## 1. Matriz de Covariância Amostral Completa ($Cov(X_i, X_j)$)

A covariância quantifica a dispersão conjunta das variáveis (na unidade original ao quadrado ou produto das unidades):

| Variável | Estudo Tradicional (Fator A) | Horas GenAI (Fator B) | Nível Ansiedade (Fator C) | Delta GPA (Resposta Y) |
| :--- | :---: | :---: | :---: | :---: |
| **Estudo Tradicional (Fator A)** | **27,9689** *(Var)* | -8,7079 | -0,1752 | **+0,3933** |
| **Horas GenAI (Fator B)** | -8,7079 | **93,2046** *(Var)* | +6,3542 | **-0,1152** |
| **Nível Ansiedade (Fator C)** | -0,1752 | +6,3542 | **4,9670** *(Var)* | **-0,0099** |
| **Delta GPA (Resposta Y)** | **+0,3933** | **-0,1152** | **-0,0099** | **0,0373** *(Var)* |

---

## 2. Matriz de Correlação Linear de Pearson ($r$)

Normaliza a covariância pelos desvios padrões, medindo o grau de alinhamento linear em uma escala de $-1$ a $+1$:

| Variável | Estudo Tradicional (Fator A) | Horas GenAI (Fator B) | Nível Ansiedade (Fator C) | Delta GPA (Resposta Y) |
| :--- | :---: | :---: | :---: | :---: |
| **Estudo Tradicional (Fator A)** | 1,0000 | -0,1706 | -0,0149 | **+0,3849** |
| **Horas GenAI (Fator B)** | -0,1706 | 1,0000 | +0,2953 | **-0,0618** |
| **Nível Ansiedade (Fator C)** | -0,0149 | +0,2953 | 1,0000 | **-0,0230** |
| **Delta GPA (Resposta Y)** | **+0,3849** | **-0,0618** | **-0,0230** | 1,0000 |

---

## 3. Matriz de Correlação Parcial ($r_{\text{parcial}}$)

Mede a correlação direta e pura entre cada par de variáveis, **controlando e isolando matematicamente o efeito das outras duas variáveis**:

| Variável | Estudo Tradicional (Fator A) | Horas GenAI (Fator B) | Nível Ansiedade (Fator C) | Delta GPA (Resposta Y) |
| :--- | :---: | :---: | :---: | :---: |
| **Estudo Tradicional (Fator A)** | 1,0000 | -0,1647 | +0,0428 | **+0,3811** |
| **Horas GenAI (Fator B)** | -0,1647 | 1,0000 | +0,2973 | **+0,0103** |
| **Nível Ansiedade (Fator C)** | +0,0428 | +0,2973 | 1,0000 | **-0,0209** |
| **Delta GPA (Resposta Y)** | **+0,3811** | **+0,0103** | **-0,0209** | 1,0000 |

---

## 4. Testes de Significância e Associação com a Resposta $Y$ (Delta GPA)

Abaixo está o detalhamento dos testes inferenciais de cada fator com a variável resposta $Y$:

### 4.1 Fator A: Tempo de Estudo Tradicional (`Traditional_Study_Hours`)
- **Covariância Amostral:** $Cov(A, Y) = +0,3933$
- **Correlação de Pearson ($r$):** **$+0,3849$**
- **Intervalo de Confiança 95% (Fisher Z):** $[+0,3553 \,;\, +0,4137]$
- **Estatística do Teste $t$:** $t = 23,8716$ ($p = 2,96 \times 10^{-116}$ — altamente significante)
- **Coeficiente de Determinação ($r^2$):** $0,1481$ (**$14,81\%$** da variabilidade de $Y$ é explicada linearmente pelo estudo tradicional)
- **Correlação de Spearman ($\rho$):** $+0,3841$ ($p = 9,95 \times 10^{-116}$)
- **Correlação Parcial:** $+0,3811$
- **Diagnóstico:** O estudo tradicional é um preditor direto, estável e independente do ganho de notas. Mesmo após descontar a influência do uso de IA e da ansiedade, seu efeito permanece intacto ($r_{\text{parcial}} = +0,3811$).

### 4.2 Fator B: Nível de Utilização de GenAI (`Weekly_GenAI_Hours`)
- **Covariância Amostral:** $Cov(B, Y) = -0,1152$
- **Correlação Bruta de Pearson ($r$):** $-0,0618$ ($p = 0,0004$, IC 95%: $[-0,0958 \,;\, -0,0276]$)
- **Coeficiente de Determinação ($r^2$):** $0,0038$ ($0,38\%$ de variância explicada)
- **Correlação de Spearman ($\rho$):** $+0,0223$ ($p = 0,2021$ — não significante)
- **Correlação Parcial:** **$+0,0103$** ($p > 0,05$ — nula)
- **Diagnóstico Revelador:** A correlação linear bruta levemente negativa ($-0,0618$) é um **efeito espúrio decorrente do *trade-off* de tempo**: alunos que usam IA em excesso reduzem suas horas de estudo tradicional ($r_{AB} = -0,1706$). Quando controlamos o tempo de estudo tradicional e a ansiedade, a correlação pura da IA com o GPA torna-se praticamente zero ($+0,0103$). A IA por si só não prejudica nem garante nota; seu efeito depende da **interação com o estudo tradicional** (como visto no tratamento $A^+ B^+$).

### 4.3 Fator C: Nível de Ansiedade em Exames (`Anxiety_Level_During_Exams`)
- **Covariância Amostral:** $Cov(C, Y) = -0,0099$
- **Correlação de Pearson ($r$):** $-0,0230$ ($p = 0,1885$ — não significante a $\alpha = 0,05$)
- **Intervalo de Confiança 95%:** $[-0,0572 \,;\, +0,0113]$ (o zero está contido no intervalo)
- **Correlação Parcial:** $-0,0209$
- **Diagnóstico:** A ansiedade isoladamente não tem relação linear direta com o ganho de GPA. No entanto, ela covaria fortemente com o uso de IA ($Cov = +6,3542$, $r = +0,2953, p < 0,0001$), atuando como variável moderadora e gerando ruído nos tratamentos desestabilizados.

---

## 5. Novos Gráficos com Guardrails (Individuais e Legendas Externas)

Disponíveis em [figures/](file:///home/wagner/pcc170/nova_entrega/figures/):
- `31_matriz_covariancia_fatores_e_resposta.png`: Heatmap completo da matriz de covariância amostral com rótulos detalhados.
- `32_matriz_correlacao_pearson_fatores.png`: Matriz triangular de correlação de Pearson ($r$).
- `33_correlacao_fatores_com_delta_gpa_ic95.png`: Gráfico de barras dos coeficientes de Pearson com intervalos de confiança de 95% (Fisher Z) e classificação de significância.
- `34_comparativo_correlacao_linear_parcial_spearman.png`: Comparativo lado a lado de Correlação Linear Bruta, Monótona (Spearman) e Parcial Controlada.
- `35_correlacao_dispersao_estudo_tradicional_vs_delta_gpa.png`: Diagrama de dispersão e reta de regressão do Fator A vs Delta GPA (*Correlação Positiva Moderada/Forte*, $r = +0,3849$).
- `36_correlacao_dispersao_genai_vs_delta_gpa.png`: Diagrama de dispersão e reta de regressão do Fator B vs Delta GPA (*Correlação Muito Fraca / Quase Nula*, $r = -0,0618$).
- `37_correlacao_dispersao_ansiedade_vs_delta_gpa.png`: Diagrama de dispersão com jitter e reta de regressão do Fator C vs Delta GPA (*Sem Correlação Linear*, $r = -0,0230$).
- `38_correlacao_par_fatores_a_vs_b.png`: Diagrama de dispersão e reta de regressão entre Estudo Tradicional (A) e Horas GenAI (B) (*Correlação Negativa Fraca/Moderada - Trade-off*, $r = -0,1706$).
- `39_correlacao_par_fatores_a_vs_c.png`: Diagrama de dispersão e reta de regressão entre Estudo Tradicional (A) e Ansiedade (C) (*Sem Correlação / Ortogonal*, $r = -0,0149$).
- `40_correlacao_par_fatores_b_vs_c.png`: Diagrama de dispersão e reta de regressão entre GenAI (B) e Ansiedade (C) (*Correlação Positiva Moderada*, $r = +0,2953$).
- `41_correlacao_interacao_triplice_axbxc_vs_delta_gpa.png`: Diagrama de dispersão e reta de regressão do termo de interação tríplice padronizado ($z_A \cdot z_B \cdot z_C$) vs Delta GPA ($Y$) (*Correlação Positiva Significante*, $r = +0,1183$).
