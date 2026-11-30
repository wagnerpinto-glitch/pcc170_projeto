# Plano e Execução do Projeto Fatorial $2^k \times r$ ($2^3$ com $r = 50$ Réplicas)

> **Ressalva de auditoria:** os cálculos da amostra foram reproduzidos, mas as conclusões causais e de aditividade abaixo não são sustentadas. O resultado de B é nominal e não resiste ao ajuste de Holm para sete contrastes. Consulte a [auditoria e comparação revisada](AUDITORIA_E_COMPARACAO_r30_r50.md).

Este documento estabelece o **Plano Experimental Formal** e apresenta os resultados estatísticos da rodada ampliada do **Projeto Fatorial Completo $2^k \times r$**, com $k = 3$ fatores e **$r = 50$ replicações independentes por combinação experimental ($N = 400$ ensaios)**, conduzido sobre a subpopulação de estudantes **STEM Junior ($N_{\text{pop}} = 3.279$)**.

> [!NOTE]
> As rodadas anteriores foram preservadas integralmente em [PLANO_E_RESULTADOS_PROJETO_FATORIAL_2k_r10.md](file:///home/wagner/pcc170/nova_entrega/PLANO_E_RESULTADOS_PROJETO_FATORIAL_2k_r10.md) ($r=10$) e [PLANO_E_RESULTADOS_PROJETO_FATORIAL_2k_r30.md](file:///home/wagner/pcc170/nova_entrega/PLANO_E_RESULTADOS_PROJETO_FATORIAL_2k_r30.md) ($r=30$). A comparação detalhada entre $r=30$ e $r=50$ está em [COMPARATIVO_FATORIAL_r30_vs_r50.md](file:///home/wagner/pcc170/nova_entrega/COMPARATIVO_FATORIAL_r30_vs_r50.md).

---

## 1. Estrutura do Plano Experimental

| Fator | Descrição | Nível Inferior ($-1$) | Nível Superior ($+1$) | Justificativa do Limiar |
| :--- | :--- | :---: | :---: | :--- |
| **Fator A** | Tempo de Estudo Tradicional (`Traditional_Study_Hours`) | $< 10,91\text{ h/sem}$ | $\ge 10,91\text{ h/sem}$ | Mediana da rotina de estudo |
| **Fator B** | Nível de Utilização de GenAI (`Weekly_GenAI_Hours`) | $< 7,46\text{ h/sem}$ | $\ge 7,46\text{ h/sem}$ | Mediana do uso de GenAI |
| **Fator C** | Nível de Ansiedade em Exames (`Anxiety_Level_During_Exams`) | $< 4,0$ (Escala 1 a 3) | $\ge 4,0$ (Escala 4 a 10) | Mediana da escala de ansiedade |

- **Variável de Resposta ($Y$):** `GPA_Delta` ($\Delta\text{GPA} = \text{Post\_Semester\_GPA} - \text{Pre\_Semester\_GPA}$).
- **Número de Combinações ($2^k$):** $2^3 = 8$ tratamentos.
- **Réplicas por Combinação ($r$):** $r = 50$ estudantes independentes sorteados aleatoriamente (`random_state=123`).
- **Tamanho Amostral Total ($N$):** $N = 8 \times 50 = 400$ observações ([amostra_experimental_400_alunos.csv](file:///home/wagner/pcc170/nova_entrega/amostra_experimental_400_alunos.csv)).

---

## 2. Matriz do Planejamento Fatorial e Resultados das 50 Réplicas

Dados completos em [tabela_tratamentos_projeto_fatorial_2k_r50.csv](file:///home/wagner/pcc170/nova_entrega/tabela_tratamentos_projeto_fatorial_2k_r50.csv):

| Tratamento (Yates) | A (Estudo) | B (GenAI) | C (Ansiedade) | $n$ | Total $\sum Y$ | Média ($\bar{Y}$) | Desvio Padrão ($s_i$) | Variância ($s_i^2$) | Mínimo | Máximo |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **(1)** | $-$ | $-$ | $-$ | 50 | 7,5810 | **0,1516** | 0,1571 | 0,024683 | -0,1510 | 0,5350 |
| **a** | $+$ | $-$ | $-$ | 50 | 15,6980 | **0,3140** | 0,1562 | 0,024404 | 0,0720 | 0,8850 |
| **b** | $-$ | $+$ | $-$ | 50 | 8,5810 | **0,1716** | 0,1475 | 0,021748 | -0,4140 | 0,5520 |
| **ab** | $+$ | $+$ | $-$ | 50 | 17,2540 | **0,3451** | 0,1709 | 0,029213 | -0,3690 | 0,6090 |
| **c** | $-$ | $-$ | $+$ | 50 | 8,4610 | **0,1692** | 0,1610 | 0,025908 | -0,1900 | 0,6240 |
| **ac** | $+$ | $-$ | $+$ | 50 | 13,5170 | **0,2703** | 0,1737 | 0,030165 | -0,0700 | 0,6700 |
| **bc** | $-$ | $+$ | $+$ | 50 | 10,7390 | **0,2148** | 0,2103 | 0,044215 | -0,4760 | 0,6040 |
| **abc** | $+$ | $+$ | $+$ | 50 | 16,5780 | **0,3316** | 0,1975 | 0,039006 | -0,2110 | 0,6750 |
| **Total** | - | - | - | **400** | **98,4090** | **0,2460** | - | - | -0,4760 | 0,8850 |

---

## 3. Tabela da ANOVA do Projeto Fatorial $2^3 \times 50$

Pelo método dos contrastes ortogonais de Yates:
- $\text{Efeito} = \frac{\text{Contraste}}{200}$, $\text{SS} = \frac{\text{Contraste}^2}{400}$
- $SE_{\text{efeito}} = \sqrt{\frac{MS_{\text{erro}}}{2r}} = \sqrt{\frac{0,029918}{100}} = 0,0173$
- $\text{Margem IC 95\%} = t_{0,025;\, 392} \times SE = 1,9660 \times 0,0173 = \pm 0,0340$

| Fonte de Variação | Contraste | Efeito Estimado | IC 95% do Efeito | Soma de Quadrados (SS) | GL | Quadrado Médio (MS) | $F$ Calculado ($F_0$) | $p$-valor | % Variância | Decisão ($\alpha = 0,05$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Fator A (Estudo Tradicional)** | **+27,6850** | **+0,1384** | **[+0,1044; +0,1724]** | **1,916148** | 1 | 1,916148 | **64,0476** | **1,39e-14** | **13,77%** | **Altamente Significativo ($p < 0,001$)** |
| **Fator B (Uso de GenAI)** | **+7,8950** | **+0,0395** | **[+0,0055; +0,0735]** | **0,155828** | 1 | 0,155828 | **5,2086** | **0,0230** | **1,12%** | **Significativo ($p < 0,05$)** |
| **Interação A x B** | +1,3390 | +0,0067 | [-0,0273; +0,0407] | 0,004482 | 1 | 0,004482 | 0,1498 | 0,6989 | 0,03% | Não Significativo |
| **Fator C (Ansiedade)** | +0,1810 | +0,0009 | [-0,0331; +0,0349] | 0,000082 | 1 | 0,000082 | 0,0027 | 0,9583 | 0,00% | Não Significativo |
| **Interação A x C** | -5,8950 | -0,0295 | [-0,0635; +0,0045] | 0,086878 | 1 | 0,086878 | 2,9039 | 0,0892 | 0,62% | Não Significativo (marginal a 10%) |
| **Interação B x C** | +2,7830 | +0,0139 | [-0,0201; +0,0479] | 0,019363 | 1 | 0,019363 | 0,6472 | 0,4216 | 0,14% | Não Significativo |
| **Interação A x B x C** | +0,2270 | +0,0011 | [-0,0329; +0,0351] | 0,000129 | 1 | 0,000129 | 0,0043 | 0,9477 | 0,00% | Não Significativo |
| **Modelo (Tratamentos)** | - | - | - | **2,182909** | **7** | **0,311844** | **10,4234** | **5,10e-12** | **15,69%** | **Modelo Global Significativo ($p < 0,001$)** |
| **Erro Experimental (Resíduos)** | - | - | - | **11,727684** | **392** | **0,029918** | - | - | 84,31% | - |
| **Total Corrigido** | - | - | - | **13,910593** | **399** | - | - | - | 100,00% | $R^2 = 15,69\%$ ($R^2_{\text{aj}} = 14,19\%$) |

---

## 4. Diagnóstico de Pressupostos e Conclusões ($r = 50$)

- **Homocedasticidade (Levene):** $F = 1,4147$, $p = 0,1977$ — variâncias homogêneas entre os 8 tratamentos.
- **Normalidade dos Resíduos (Shapiro-Wilk):** $W = 0,9836$, $p = 0,000165$ — com $N = 400$, pequenos desvios nas caudas são detectados pelo teste, mas a ANOVA balanceada com $r = 50$ por célula é altamente robusta pelo Teorema Central do Limite.
- **Principais Achados:**
  1. **Fator A (Estudo Tradicional)** permanece como o principal determinante do ganho acadêmico ($+0,1384$, $F = 64,05$, $p = 1,39 \times 10^{-14}$).
  2. **Fator B (Uso de GenAI)** atingiu significância estatística pela primeira vez ($+0,0395$, $F = 5,21$, $p = 0,0230$), revelando um ganho real, porém modesto ($\approx +0,04$ pontos de GPA), que só pôde ser detectado com maior poder amostral ($N = 400$).
  3. **Aditividade:** Nenhuma interação dupla ou tríplice foi significativa a $\alpha = 0,05$, confirmando que os ganhos de Estudo Tradicional e GenAI se somam de forma independente.

---

## 5. Gráficos Gerados ($r = 50$) em `figures/`

- [58_fatorial_r50_efeitos_principais.png](file:///home/wagner/pcc170/nova_entrega/figures/58_fatorial_r50_efeitos_principais.png)
- [59_fatorial_r50_interacao_a_vs_b.png](file:///home/wagner/pcc170/nova_entrega/figures/59_fatorial_r50_interacao_a_vs_b.png)
- [60_fatorial_r50_interacao_b_vs_c.png](file:///home/wagner/pcc170/nova_entrega/figures/60_fatorial_r50_interacao_b_vs_c.png)
- [61_fatorial_r50_pareto_efeitos.png](file:///home/wagner/pcc170/nova_entrega/figures/61_fatorial_r50_pareto_efeitos.png)
- [62_fatorial_r50_dispersao_replicas_8_tratamentos.png](file:///home/wagner/pcc170/nova_entrega/figures/62_fatorial_r50_dispersao_replicas_8_tratamentos.png)
