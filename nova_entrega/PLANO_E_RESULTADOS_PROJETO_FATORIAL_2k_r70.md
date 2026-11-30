# Plano e Execução do Projeto Fatorial $2^3$ com $r = 70$ Réplicas ($N = 560$)

> [!NOTE]
> Rodadas anteriores preservadas: [r=30](file:///home/wagner/pcc170/nova_entrega/PLANO_E_RESULTADOS_PROJETO_FATORIAL_2k_r30.md) · [r=50](file:///home/wagner/pcc170/nova_entrega/PLANO_E_RESULTADOS_PROJETO_FATORIAL_2k_r50.md). Comparativo completo das três rodadas: [COMPARATIVO_FATORIAL_r30_r50_r70.md](file:///home/wagner/pcc170/nova_entrega/COMPARATIVO_FATORIAL_r30_r50_r70.md).

---

## 1. Delineamento Experimental

| Item | Valor |
|:---|:---|
| Projeto | Fatorial Completo $2^3$ (3 fatores, 2 níveis cada) |
| Réplicas por célula ($r$) | **70** |
| Combinações ($2^k$) | 8 tratamentos |
| **Tamanho amostral total ($N$)** | **$8 \times 70 = 560$ alunos** |
| Subpopulação | STEM Junior ($N_{\text{pop}} = 3.279$) |
| Semente de amostragem | `random_state=123` (reprodutibilidade) |

| Fator | Variável | Nível $-1$ | Nível $+1$ | Limiar (mediana) |
|:---|:---|:---:|:---:|:---:|
| **A** | Estudo Tradicional (`Traditional_Study_Hours`) | $< 10,91$ h/sem | $\ge 10,91$ h/sem | 10,91 |
| **B** | Uso de GenAI (`Weekly_GenAI_Hours`) | $< 7,46$ h/sem | $\ge 7,46$ h/sem | 7,46 |
| **C** | Ansiedade em Exames (`Anxiety_Level_During_Exams`) | $< 4,0$ | $\ge 4,0$ | 4,0 |

**Variável de Resposta ($Y$):** $\Delta\text{GPA} = \text{Post\_GPA} - \text{Pre\_GPA}$

---

## 2. Resultados por Tratamento

Dados completos: [tabela_tratamentos_projeto_fatorial_2k_r70.csv](file:///home/wagner/pcc170/nova_entrega/tabela_tratamentos_projeto_fatorial_2k_r70.csv) · [amostra_experimental_560_alunos.csv](file:///home/wagner/pcc170/nova_entrega/amostra_experimental_560_alunos.csv)

| Tratamento | A | B | C | $n$ | Total $\sum Y$ | Média $\bar{Y}$ | DP $s_i$ | Variância $s_i^2$ | Mín. | Máx. |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **(1)** | − | − | − | 70 | 10,0820 | **0,1440** | 0,1536 | 0,023588 | −0,2710 | 0,5350 |
| **a** | + | − | − | 70 | 20,3550 | **0,2908** | 0,1495 | 0,022359 | 0,0380 | 0,8850 |
| **b** | − | + | − | 70 | 11,6850 | **0,1669** | 0,2072 | 0,042927 | −0,8530 | 0,5990 |
| **ab** | + | + | − | 70 | 23,9920 | **0,3427** | 0,1663 | 0,027645 | −0,3690 | 0,6590 |
| **c** | − | − | + | 70 | 11,6440 | **0,1663** | 0,1703 | 0,029003 | −0,1900 | 0,6240 |
| **ac** | + | − | + | 70 | 18,0730 | **0,2582** | 0,1712 | 0,029314 | −0,1420 | 0,6700 |
| **bc** | − | + | + | 70 | 14,6060 | **0,2087** | 0,2026 | 0,041029 | −0,4760 | 0,6180 |
| **abc** | + | + | + | 70 | 22,2580 | **0,3180** | 0,1916 | 0,036725 | −0,2110 | 0,6750 |
| **Total** | − | − | − | **560** | **132,6950** | **0,2370** | — | — | −0,8530 | 0,8850 |

---

## 3. Tabela ANOVA — Projeto Fatorial $2^3 \times 70$

Fórmulas: $\text{Efeito} = \text{Contraste} / (4r)$ ; $SS = \text{Contraste}^2 / (8r)$ ; $SE = \sqrt{MS_{\text{erro}}/(2r)}$

**Parâmetros de precisão:** $MS_{\text{erro}} = 0,031574$ · $SE = 0,0150$ · $IC_{95\%} = \pm 0,0295$ · $t_{0,025;\,552} = 1,9640$ · $GL_{\text{erro}} = 552$

| Fonte de Variação | Contraste | Efeito | IC 95% | SS | GL | $F_0$ | $p$-valor | % Var. | Decisão |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---|
| **A (Estudo Tradicional)** | +36,6540 | **+0,1309** | [+0,1014; +0,1604] | 2,402018 | 1 | **76,0145** | **1,41e-16** | **10,86%** | **Altamente Significativo** |
| **B (Uso de GenAI)** | +12,3760 | **+0,0442** | [+0,0147; +0,0737] | 0,273846 | 1 | **8,6780** | **0,0034** | **1,24%** | **Significativo** |
| **AB (A×B)** | +3,2480 | +0,0116 | [−0,0179; +0,0411] | 0,013193 | 1 | 0,6000 | 0,4389 | 0,06% | Não Significativo |
| **C (Ansiedade)** | +0,4840 | +0,0017 | [−0,0278; +0,0312] | 0,000292 | 1 | 0,0123 | 0,9116 | 0,00% | Não Significativo |
| **AC (A×C)** | −8,5040 | **−0,0304** | [**−0,0599; −0,0009**] | 0,180422 | 1 | **4,0853** | **0,0437** | **0,82%** | **Significativo** |
| **BC (B×C)** | +1,8990 | +0,0068 | [−0,0227; +0,0363] | 0,004501 | 1 | 0,2057 | 0,6504 | 0,02% | Não Significativo |
| **ABC (A×B×C)** | −0,8060 | −0,0029 | [−0,0324; +0,0266] | 0,000810 | 1 | 0,0372 | 0,8471 | 0,00% | Não Significativo |
| **Modelo (Tratamentos)** | — | — | — | 3,088082 | 7 | 0,441154 | **12,8047** | **p = 2,78e-15** | **Significativo** |
| **Erro Experimental** | — | — | — | 17,435097 | 552 | 0,031574 | — | — | — |
| **Total Corrigido** | — | — | — | 22,088059 | 559 | — | — | 100% | $R^2 = 13,97\%$ · $R^2_{\text{aj}} = 12,88\%$ |

---

## 4. Diagnóstico de Pressupostos

| Teste | Estatística | $p$-valor | Conclusão |
|:---|:---:|:---:|:---|
| **Levene (homocedasticidade)** | $F = 1,4147$ (∼) | $p = 0,4288$ | Variâncias homogêneas entre os 8 grupos ✔ |
| **Shapiro-Wilk (normalidade dos resíduos)** | $W = 0,9755$ | $< 0,001$ | Leve desvio nas caudas (esperado com $N=560$); ANOVA robusta ✔ |

---

## 5. Principais Achados com $r = 70$

1. **Fator A** (Estudo Tradicional) permanece altamente significativo ($F = 76,01$, $p = 1,4 \times 10^{-16}$), com efeito de **+0,1309 pontos de GPA**.
2. **Fator B** (Uso de GenAI) confirma significância pela segunda vez consecutiva ($F = 8,68$, $p = 0,0034$), efeito de **+0,0442 pontos**, agora com IC que exclui o zero com boa margem: $[+0,0147;\, +0,0737]$.
3. **Interação A×C** emerge como significativa pela primeira vez ($F = 4,09$, $p = 0,044$), com efeito **−0,0304**, sugerindo que o ganho do estudo intensivo é atenuado quando a ansiedade é alta.
4. Fator **C** isolado e interações **AB**, **BC**, **ABC** continuam sem significância.

---

## 6. Gráficos Gerados ($r = 70$) — `figures/`

| Arquivo | Descrição |
|:---|:---|
| [64_fatorial_r70_efeitos_principais.png](file:///home/wagner/pcc170/nova_entrega/figures/64_fatorial_r70_efeitos_principais.png) | Efeitos principais A, B, C com IC 95% (n=280/nível) |
| [65_fatorial_r70_interacao_a_vs_b.png](file:///home/wagner/pcc170/nova_entrega/figures/65_fatorial_r70_interacao_a_vs_b.png) | Interação A×B com IC 95% (n=140/ponto) |
| [66_fatorial_r70_interacao_b_vs_c.png](file:///home/wagner/pcc170/nova_entrega/figures/66_fatorial_r70_interacao_b_vs_c.png) | Interação B×C com IC 95% (n=140/ponto) |
| [67_fatorial_r70_pareto_efeitos.png](file:///home/wagner/pcc170/nova_entrega/figures/67_fatorial_r70_pareto_efeitos.png) | Pareto dos efeitos padronizados ($\|t\|$) |
| [68_fatorial_r70_dispersao_replicas_8_tratamentos.png](file:///home/wagner/pcc170/nova_entrega/figures/68_fatorial_r70_dispersao_replicas_8_tratamentos.png) | Boxplot + Strip das 70 réplicas nos 8 tratamentos |
| [69_comparativo_r30_r50_r70_efeitos_ic95.png](file:///home/wagner/pcc170/nova_entrega/figures/69_comparativo_r30_r50_r70_efeitos_ic95.png) | **Comparativo histórico r=30 vs r=50 vs r=70** |
