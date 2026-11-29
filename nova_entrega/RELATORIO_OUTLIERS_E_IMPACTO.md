# Relatório de Diagnóstico de Outliers, Perfil Comportamental e Impacto no Experimento Fatorial $2^k \times r$

Este relatório apresenta a análise sistemática de **outliers** (valores atípicos e extremos) para os fatores do experimento e a variável resposta na subpopulação de **estudantes STEM Junior ($N = 3.279$)**, avaliando:
1. Métodos de detecção adotados: **Critério de Tukey ($1,5 \times IQR$ e $3,0 \times IQR$)** e **Escore Padronizado ($|z| > 3$)**.
2. Perfil qualitativo e comportamental dos estudantes atípicos.
3. Teste de sensibilidade e impacto real nos coeficientes de correlação e nas médias dos 8 tratamentos fatoriais ($2^3$).

---

## 1. Tabela Sistemática de Detecção de Outliers por Variável

| Variável / Papel no Experimento | Q1 (25%) | Q3 (75%) | IQR | Limite Inferior Tukey | Limite Superior Tukey | Outliers Tukey ($N$ e $\%$) | Abaixo / Acima | Outliers Extremos ($3 \times IQR$) | Outliers $Z$-Score ($|z| > 3$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Delta GPA ($Y$ - Resposta)** | 0,1230 | 0,3650 | 0,2420 | -0,2400 | +0,7280 | **57 (1,74%)** | 41 abaixo / 16 acima | 2 (0,06%) | 23 (0,70%) |
| **Estudo Tradicional (Fator A)** | 7,3300 h | 14,4750 h | 7,1450 h | -3,3875 h | +25,1925 h | **21 (0,64%)** | 0 abaixo / 21 acima | 0 (0,00%) | 4 (0,12%) |
| **Uso de GenAI (Fator B)** | 3,0900 h | 14,7400 h | 11,6500 h | -14,3850 h | +32,2150 h | **158 (4,82%)** | 0 abaixo / 158 acima | 0 (0,00%) | 81 (2,47%) |
| **Ansiedade em Exames (Fator C)**| 3,0000 | 6,0000 | 3,0000 | -1,5000 | +10,5000 | **0 (0,00%)** | 0 abaixo / 0 acima | 0 (0,00%) | 0 (0,00%) |

---

## 2. Diagnóstico Detalhado por Fator

### 2.1 Fator B: Uso de GenAI (`Weekly_GenAI_Hours`) — O Ponto Crítico dos Dados
- **Identificação:** Foram detectados **158 outliers ($4,82\%$)**, todos situados exclusivamente no extremo superior, com uso semanal variando de **$32,22\text{ h}$ até $40,00\text{ h/semana}$** (média desse grupo atípico: $37,66\text{ h/sem}$).
- **Perfil Comportamental Revelador (Gráfico 45):**
  - **Risco de Burnout Extremo:** Nada menos que **92,41% dos outliers de IA estão em Alto Risco de Burnout** (contra $26,53\%$ na população regular).
  - **Dependência Psicológica:** A dependência percebida de IA atinge **$7,71$ em uma escala de 10** (contra $3,56$ na média regular).
  - **Ansiedade em Provas:** Média de **$5,93$** (contra $4,35$).
  - **Erosão do Estudo Tradicional:** Estudam apenas $8,44\text{ h}$ tradicionais por semana (contra $11,17\text{ h}$ do restante).
- **Conclusão:** Não são erros de medição ou problemas de digitação no CSV; são **outliers fenomenológicos legítimos**, representando o perfil de estudantes em esgotamento cognitivo severo que terceirizam massivamente seus estudos para chatbots.

### 2.2 Variável de Resposta ($Y$): Delta GPA (`GPA_Delta`)
- **Identificação:** 57 outliers ($1,74\%$), sendo 41 com perdas severas de nota ($\Delta\text{GPA} < -0,24$, atingindo mínimas de $-0,8530$) e 16 com ganhos excepcionais ($\Delta\text{GPA} > +0,728$, atingindo máximas de $+0,8850$).
- A grande assimetria nos outliers de GPA (41 quedas acentuadas contra 16 altas) concentra-se justamente nos alunos com pouco estudo tradicional associado ao uso excessivo de IA (`A(-) B(+)`).

### 2.3 Fator A: Estudo Tradicional (`Traditional_Study_Hours`)
- **Identificação:** Apenas 21 estudantes ($0,64\%$) superam $25,2\text{ h/semana}$ de estudo tradicional. Representam alunos com dedicação acadêmica atípica, sem distorcer a massa central da distribuição.

### 2.4 Fator C: Ansiedade (`Anxiety_Level_During_Exams`)
- **Identificação:** **Zero outliers ($0,00\%$)**. Por ser uma escala padronizada de 1 a 10 e o IQR ser de 3 pontos ($[3 ; 6]$), a cerca de Tukey abrange o intervalo $[-1,5 ; 10,5]$, contendo perfeitamente todos os dados.

---

## 3. Teste de Sensibilidade: Impacto dos Outliers no Experimento

Abaixo compara-se o conjunto original completo ($N = 3.279$) com o conjunto restrito após a remoção de todos os outliers identificados por Tukey ($N_{\text{clean}} = 3.061$, remoção de $6,65\%$ da amostra):

### 3.1 Impacto nos Coeficientes de Correlação com Delta GPA ($Y$)

| Fator | Pearson Original ($N=3.279$) | Pearson Sem Outliers ($N=3.061$) | Variação ($\Delta r$) | Diagnóstico do Impacto |
| :--- | :---: | :---: | :---: | :--- |
| **Estudo Tradicional (Fator A)** | **+0,3849** ($p < 10^{-115}$) | **+0,3720** ($p < 10^{-100}$) | -0,0129 | **Altamente Robusto:** O efeito do estudo individual é perene e independe de extremos. |
| **Uso de GenAI (Fator B)** | **-0,0618** ($p = 0,0004$) | **+0,0085** ($p = 0,6402$ - NS) | **+0,0703** | **Sensível:** A correlação linear negativa bruta era puxada quase que inteiramente pelos 158 alunos em burnout (>32h de IA). Sem eles, a relação direta é **perfeitamente nula**. |
| **Ansiedade em Exames (Fator C)**| **-0,0230** ($p = 0,1885$) | **-0,0069** ($p = 0,7009$) | +0,0161 | **Estável:** Permanece nula em ambos os cenários. |

### 3.2 Impacto nas Médias dos 8 Tratamentos Fatoriais ($2^3$)

| Tratamento ($A, B, C$) | Média Original | Média Sem Outliers | Variação de Média | Variância Original | Variância Sem Outliers |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **`A(-) B(-) C(-)`** | 0,1726 | 0,1777 | +0,0051 | 0,0289 | 0,0269 |
| **`A(-) B(-) C(+)`** | 0,1717 | 0,1765 | +0,0048 | 0,0285 | 0,0265 |
| **`A(-) B(+) C(-)`** | 0,2009 | 0,2103 | +0,0094 | 0,0357 | 0,0280 |
| **`A(-) B(+) C(+)`** | **0,1816** | **0,2020** | **+0,0204** | **0,0459** | **0,0338** *(Queda de 26% na Var)* |
| **`A(+) B(-) C(-)`** | 0,2822 | 0,2755 | -0,0067 | 0,0271 | 0,0239 |
| **`A(+) B(-) C(+)`** | 0,2989 | 0,2947 | -0,0042 | 0,0282 | 0,0268 |
| **`A(+) B(+) C(-)`** | **0,3157** | **0,3213** | +0,0056 | 0,0334 | 0,0265 |
| **`A(+) B(+) C(+)`** | 0,3084 | 0,3037 | -0,0047 | 0,0351 | 0,0303 |

---

## 4. Recomendações Metodológicas para o Projeto Fatorial $2^k \times r$

1. **Manutenção dos Dados no Modelo Fatorial:**
   - Como os níveis dos fatores $A$, $B$ e $C$ são classificados pela **Mediana** (que é uma estatística não-paramétrica imune a outliers), os valores atípicos não alteram a alocação dos estudantes nas 8 células experimentais.
   - Os contrastes e as conclusões do projeto fatorial mantêm rigorosamente o mesmo ordenamento com ou sem os outliers (por exemplo, `A(+) B(+) C(-)` continua sendo o tratamento líder com média $+0,32$, e os tratamentos `A(-)` continuam no patamar inferior de $\approx +0,18$ a $+0,20$).
2. **Tratamento Especial para o Fenômeno de Burnout:**
   - Os 158 estudantes com $>32\text{ h}$ de IA não devem ser descartados como "ruído", mas reportados como um **grupo de risco de saturação tecnológica e esgotamento**.

---

## 5. Novos Gráficos Gerados em `figures/`

- [42_outliers_tukey_delta_gpa.png](file:///home/wagner/pcc170/nova_entrega/figures/42_outliers_tukey_delta_gpa.png): Boxplot com demarcação dos limites de Tukey e pontos atípicos de Delta GPA.
- [43_outliers_tukey_genai_horas.png](file:///home/wagner/pcc170/nova_entrega/figures/43_outliers_tukey_genai_horas.png): Diagnóstico da cauda superior de horas de GenAI (> 32,2 h).
- [44_outliers_tukey_estudo_tradicional.png](file:///home/wagner/pcc170/nova_entrega/figures/44_outliers_tukey_estudo_tradicional.png): Boxplot com limite superior de estudo tradicional.
- [45_perfil_outliers_genai_vs_populacao.png](file:///home/wagner/pcc170/nova_entrega/figures/45_perfil_outliers_genai_vs_populacao.png): Gráfico de barras comparando o perfil emocional e acadêmico dos outliers de IA vs população regular (evidenciando 92% de burnout).
- [46_impacto_outliers_medias_fatoriais_2k.png](file:///home/wagner/pcc170/nova_entrega/figures/46_impacto_outliers_medias_fatoriais_2k.png): Comparativo das médias dos 8 tratamentos fatoriais no cenário original vs cenário sem outliers.
