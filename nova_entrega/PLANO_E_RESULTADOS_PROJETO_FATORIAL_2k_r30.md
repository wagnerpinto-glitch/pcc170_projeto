# Plano e Execução do Projeto Fatorial $2^k \times r$ ($2^3$ com $r = 30$ Réplicas)

> **Ressalva de auditoria:** trata-se de dados observacionais, não de fatores atribuídos experimentalmente; ausência de significância não prova aditividade ou ausência de efeito. A amostra de 30 está contida na de 50. Consulte a [auditoria revisada](AUDITORIA_E_COMPARACAO_r30_r50.md).

Este documento estabelece o **Plano Experimental Formal** e apresenta os resultados estatísticos da nova rodada do **Projeto Fatorial Completo $2^k \times r$**, com $k = 3$ fatores e **$r = 30$ replicações independentes por combinação experimental ($N = 240$ ensaios)**, conduzido sobre a subpopulação de estudantes **STEM Junior ($N_{\text{pop}} = 3.279$)**.

> [!NOTE]
> O histórico completo da rodada anterior ($r = 10$, $N = 80$) foi preservado integralmente em [PLANO_E_RESULTADOS_PROJETO_FATORIAL_2k_r10.md](file:///home/wagner/pcc170/nova_entrega/PLANO_E_RESULTADOS_PROJETO_FATORIAL_2k_r10.md). A análise comparativa entre as duas rodadas está documentada em [COMPARATIVO_HISTORICO_FATORIAL_r10_vs_r30.md](file:///home/wagner/pcc170/nova_entrega/COMPARATIVO_HISTORICO_FATORIAL_r10_vs_r30.md).

---

## 1. Estrutura do Plano Experimental

### 1.1 Fatores e Definição Operacional dos Níveis ($-1$ e $+1$)
Os níveis inferior ($-$) e superior ($+$) foram mantidos exatamente nos mesmos limiares objetivos (**mediana populacional** de cada fator na subpopulação STEM Junior):

| Fator | Descrição | Nível Inferior ($-1$) | Nível Superior ($+1$) | Justificativa do Limiar |
| :--- | :--- | :---: | :---: | :--- |
| **Fator A** | Tempo de Estudo Tradicional (`Traditional_Study_Hours`) | $< 10,91\text{ h/sem}$ | $\ge 10,91\text{ h/sem}$ | Ponto mediano da rotina de estudo individual |
| **Fator B** | Nível de Utilização de GenAI (`Weekly_GenAI_Hours`) | $< 7,46\text{ h/sem}$ | $\ge 7,46\text{ h/sem}$ | Ponto mediano do uso de ferramentas generativas |
| **Fator C** | Nível de Ansiedade em Exames (`Anxiety_Level_During_Exams`) | $< 4,0$ (Escala 1 a 3) | $\ge 4,0$ (Escala 4 a 10) | Ponto mediano da escala psicométrica de estresse |

- **Variável de Resposta ($Y$):** `GPA_Delta` ($\Delta\text{GPA} = \text{Post\_Semester\_GPA} - \text{Pre\_Semester\_GPA}$).
- **Número de Combinações ($2^k$):** $2^3 = 8$ tratamentos.
- **Número de Réplicas por Combinação ($r$):** $r = 30$ estudantes independentes sorteados aleatoriamente por amostragem estratificada (`random_state=123`).
- **Tamanho Amostral Total ($N$):** $N = 2^k \times r = 8 \times 30 = 240$ observações (base salva em [amostra_experimental_240_alunos.csv](file:///home/wagner/pcc170/nova_entrega/amostra_experimental_240_alunos.csv)).

---

## 2. Matriz do Planejamento Fatorial e Resultados das 30 Réplicas

Abaixo está a tabela resumo dos 8 tratamentos na **ordem padrão de Yates**, acompanhada dos totais, médias, desvios padrão, variâncias e amplitudes de $\Delta\text{GPA}$ das 30 réplicas por célula (dados completos em [tabela_tratamentos_projeto_fatorial_2k_r30.csv](file:///home/wagner/pcc170/nova_entrega/tabela_tratamentos_projeto_fatorial_2k_r30.csv)):

| Tratamento (Yates) | A (Estudo) | B (GenAI) | C (Ansiedade) | $n$ | Total $\sum Y$ | Média ($\bar{Y}$) | Desvio Padrão ($s_i$) | Variância ($s_i^2$) | Mínimo | Máximo |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **(1)** | $-$ | $-$ | $-$ | 30 | 4,2820 | **0,1427** | 0,1465 | 0,021470 | -0,1490 | 0,5350 |
| **a** | $+$ | $-$ | $-$ | 30 | 9,0590 | **0,3020** | 0,1405 | 0,019745 | 0,0720 | 0,6060 |
| **b** | $-$ | $+$ | $-$ | 30 | 5,1020 | **0,1701** | 0,1159 | 0,013437 | -0,0760 | 0,3750 |
| **ab** | $+$ | $+$ | $-$ | 30 | 9,5530 | **0,3184** | 0,1852 | 0,034299 | -0,3690 | 0,5750 |
| **c** | $-$ | $-$ | $+$ | 30 | 5,6150 | **0,1872** | 0,1791 | 0,032076 | -0,1770 | 0,6240 |
| **ac** | $+$ | $-$ | $+$ | 30 | 7,8740 | **0,2625** | 0,1625 | 0,026400 | 0,0330 | 0,6400 |
| **bc** | $-$ | $+$ | $+$ | 30 | 6,0930 | **0,2031** | 0,1868 | 0,034907 | -0,2740 | 0,6040 |
| **abc** | $+$ | $+$ | $+$ | 30 | 9,8320 | **0,3277** | 0,1779 | 0,031654 | -0,0590 | 0,6610 |
| **Total** | - | - | - | **240** | **57,4100** | **0,2392** | - | - | -0,3690 | 0,6610 |

---

## 3. Tabela da ANOVA do Projeto Fatorial $2^3 \times 30$

Pelo método dos contrastes ortogonais de Yates:
- $\text{Contraste} = X^T \cdot Y_{\text{totais}}$
- $\text{Efeito} = \frac{\text{Contraste}}{2^{k-1} \times r} = \frac{\text{Contraste}}{120}$
- $\text{Soma de Quadrados (SS)} = \frac{\text{Contraste}^2}{2^k \times r} = \frac{\text{Contraste}^2}{240}$
- $\text{Erro Padrão do Efeito (SE)} = \sqrt{\frac{MS_{\text{erro}}}{2r}} = \sqrt{\frac{0,026749}{60}} = 0,0211$
- $\text{Margem de Erro do IC 95\%} = t_{0,025;\, 232} \times SE = 1,9702 \times 0,0211 = \pm 0,0416$

| Fonte de Variação | Contraste | Efeito Estimado | IC 95% do Efeito | Soma de Quadrados (SS) | GL | Quadrado Médio (MS) | $F$ Calculado ($F_0$) | $p$-valor | % Variância | Decisão ($\alpha = 0,05$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Fator A (Estudo Tradicional)** | **+15,2260** | **+0,1269** | **[+0,0853; +0,1685]** | **0,965963** | 1 | 0,965963 | **36,1128** | **7,16e-09** | **13,22%** | **Altamente Significativo ($p < 0,001$)** |
| **Fator B (Uso de GenAI)** | +3,7500 | +0,0312 | [-0,0104; +0,0729] | 0,058594 | 1 | 0,058594 | 2,1905 | 0,140217 | 0,80% | Não Significativo |
| **Interação A x B** | +1,1540 | +0,0096 | [-0,0320; +0,0512] | 0,005549 | 1 | 0,005549 | 0,2074 | 0,649204 | 0,08% | Não Significativo |
| **Fator C (Ansiedade)** | +1,4180 | +0,0118 | [-0,0298; +0,0534] | 0,008378 | 1 | 0,008378 | 0,3132 | 0,576254 | 0,11% | Não Significativo |
| **Interação A x C** | -3,2300 | -0,0269 | [-0,0685; +0,0147] | 0,043470 | 1 | 0,043470 | 1,6252 | 0,203650 | 0,59% | Não Significativo |
| **Interação B x C** | +1,1220 | +0,0093 | [-0,0323; +0,0510] | 0,005245 | 1 | 0,005245 | 0,1961 | 0,658301 | 0,07% | Não Significativo |
| **Interação A x B x C** | +1,8060 | +0,0150 | [-0,0266; +0,0567] | 0,013590 | 1 | 0,013590 | 0,5081 | 0,476691 | 0,19% | Não Significativo |
| **Modelo (Tratamentos)** | - | - | - | **1,100789** | **7** | **0,157256** | **5,8790** | **2,67e-06** | **15,07%** | **Modelo Global Significativo ($p < 0,001$)** |
| **Erro Experimental (Resíduos)** | - | - | - | **6,205652** | **232** | **0,026749** | - | - | 84,93% | - |
| **Total Corrigido** | - | - | - | **7,306442** | **239** | - | - | - | 100,00% | $R^2 = 15,07\%$ ($R^2_{\text{aj}} = 12,50\%$) |

---

## 4. Diagnóstico de Pressupostos e Análise Experimental

### 4.1 Verificação dos Pressupostos da ANOVA
- **Homocedasticidade (Teste de Levene):** $F = 0,9410$, $p = 0,4755$. Não há evidência de heterogeneidade de variâncias entre os 8 tratamentos — o pressuposto de variância constante é plenamente atendido.
- **Normalidade dos Resíduos (Teste de Shapiro-Wilk):** $W = 0,9840$, $p = 0,0083$. Como o tamanho amostral é elevado ($N = 240$), o teste detecta desvios leves de normalidade nas caudas; contudo, em delineamentos fatoriais balanceados com $r = 30$ por célula, o teste $F$ da ANOVA é altamente robusto pelo Teorema Central do Limite.

### 4.2 Resposta à Hipótese Experimental ($r = 30$)
1. **Fator A (Estudo Tradicional) é o único determinante estatisticamente significativo ($p < 0,001$):**
   - Com $F_0 = 36,1128$ ($p = 7,16 \times 10^{-9} \ll 0,05$), elevar o estudo tradicional de $A^-$ ($< 10,91\text{ h/sem}$) para $A^+$ ($\ge 10,91\text{ h/sem}$) gera um ganho médio de **$+0,1269$ pontos no $\Delta\text{GPA}$** ($\text{IC}_{95\%}: [+0,0853;\, +0,1685]$).
2. **Fator B (Uso de GenAI) e Fator C (Ansiedade) sem significância isolada:**
   - O uso de GenAI apresentou efeito médio positivo discreto ($+0,0312$, $F = 2,1905$, $p = 0,1402$), insuficiente para rejeitar $H_0$ a $\alpha = 0,05$.
   - A ansiedade apresentou efeito principal próximo de zero ($+0,0118$, $p = 0,5763$).
3. **Ausência de Interações Significativas:**
   - Com o aumento do poder estatístico ($N = 240$), nenhuma interação dupla ($AB$, $AC$, $BC$) ou tripla ($ABC$) mostrou significância estatística ($p > 0,20$ para todas). Isso indica que o efeito benéfico do estudo tradicional ($A$) opera de forma essencialmente aditiva sobre o ganho acadêmico.

---

## 5. Gráficos Gerados ($r = 30$) no Diretório `figures/`

- [52_fatorial_r30_efeitos_principais.png](file:///home/wagner/pcc170/nova_entrega/figures/52_fatorial_r30_efeitos_principais.png): Efeitos principais ($A$, $B$, $C$) com barras de IC 95% ($\pm 0,0294$ por nível, $n = 120$/nível).
- [53_fatorial_r30_interacao_a_vs_b.png](file:///home/wagner/pcc170/nova_entrega/figures/53_fatorial_r30_interacao_a_vs_b.png): Interação $A \times B$ com barras de IC 95% ($\pm 0,0416$, $n = 60$/ponto), evidenciando retas praticamente paralelas.
- [54_fatorial_r30_interacao_b_vs_c.png](file:///home/wagner/pcc170/nova_entrega/figures/54_fatorial_r30_interacao_b_vs_c.png): Interação $B \times C$ com barras de IC 95% ($\pm 0,0416$, $n = 60$/ponto).
- [55_fatorial_r30_pareto_efeitos.png](file:///home/wagner/pcc170/nova_entrega/figures/55_fatorial_r30_pareto_efeitos.png): Diagrama de Pareto dos efeitos padronizados ($|t_{\text{calculado}}|$) frente ao limiar crítico $t_{0,025;\, 232} = 1,970$.
- [56_fatorial_r30_dispersao_replicas_8_tratamentos.png](file:///home/wagner/pcc170/nova_entrega/figures/56_fatorial_r30_dispersao_replicas_8_tratamentos.png): Boxplot e dispersão das 30 réplicas individuais em cada um dos 8 tratamentos ($N = 240$).
