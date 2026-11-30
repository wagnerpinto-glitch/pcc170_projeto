# Análise Global e Pós-Hoc: ANOVA (Tukey HSD) vs. Kruskal-Wallis (Dunn) com Bootstrap ($B = 5000$) — $r = 70$ ($N = 560$)

Este relatório consolida a comparação entre os 8 tratamentos experimentais do projeto fatorial $2^3$ ($r = 70$, $N = 560$) sob três paradigmas complementares:
1. **Paramétrico:** ANOVA One-Way + Pós-Hoc de **Tukey HSD**
2. **Não-Paramétrico:** Teste de **Kruskal-Wallis** + Pós-Hoc de **Dunn** (com correção de empates e ajustes de **Holm-Bonferroni** e **Bonferroni**)
3. **Reamostragem:** **Bootstrap ($B = 5000$)** para as estatísticas globais ($F$ e $H$), médias/medianas por tratamento e diferenças pareadas (com ajuste de Holm)

---

## 1. Testes Globais (Omnibus) + Validação Bootstrap ($B = 5000$)

| Abordagem | Estatística | GL | $p$-valor | Tamanho de Efeito | Média Bootstrap ($B=5000$) | IC 95% Bootstrap |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **ANOVA One-Way (Paramétrica)** | $F = 12,8047$ | $(7,\, 552)$ | $2,75 \times 10^{-15}$ | $\eta^2 = 0,1397$ / $\omega^2 = 0,1286$ | $F_{\text{boot}} = 14,0695$ | $[8,8814;\, 20,3315]$ |
| **Kruskal-Wallis (Não-Paramétrica)** | $H = 85,2552$ | $7$ | $1,16 \times 10^{-15}$ | $\varepsilon^2 = 0,1418$ | $H_{\text{boot}} = 91,1218$ | $[62,2268;\, 123,5683]$ |

- **Conclusão Global:** Ambas as abordagens rejeitam com força extrema ($p < 10^{-14}$) a hipótese nula de igualdade entre os 8 tratamentos, explicando aproximadamente **14% da variância/postos** ($\eta^2 = 13,97\%$, $\varepsilon^2 = 14,18\%$).

---

## 2. Estimativas por Tratamento, IC 95% Bootstrap e Agrupamentos Pós-Hoc (CLD)

Tratamentos que **não compartilham nenhuma letra** na coluna CLD diferem significativamente entre si ($\alpha = 0,05$). Dados em [tabela_tratamentos_cld_bootstrap_r70.csv](file:///home/wagner/pcc170/nova_entrega/tabela_tratamentos_cld_bootstrap_r70.csv).

| Tratamento | $n$ | Média ($\Delta$GPA) | IC 95% Boot. (Média) | Mediana | IC 95% Boot. (Mediana) | Posto Médio (KW) | CLD Tukey | CLD Dunn (Holm) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **ab** ($A^+B^+C^-$) | 70 | **0,3427** | $[0,3015;\, 0,3806]$ | **0,3475** | $[0,3070;\, 0,3815]$ | **379,35** | **a** | **a** |
| **abc** ($A^+B^+C^+$) | 70 | **0,3180** | $[0,2736;\, 0,3622]$ | **0,2985** | $[0,2625;\, 0,3785]$ | **346,78** | **a** | **ab** |
| **a** ($A^+B^-C^-$) | 70 | **0,2908** | $[0,2568;\, 0,3265]$ | **0,2780** | $[0,2265;\, 0,3075]$ | **326,11** | **ab** | **abc** |
| **ac** ($A^+B^-C^+$) | 70 | 0,2582 | $[0,2192;\, 0,2979]$ | 0,2575 | $[0,2095;\, 0,3055]$ | 296,61 | abc | bcd |
| **bc** ($A^-B^+C^+$) | 70 | 0,2087 | $[0,1598;\, 0,2564]$ | 0,2290 | $[0,1635;\, 0,2660]$ | 262,37 | bcd | cde |
| **b** ($A^-B^+C^-$) | 70 | 0,1669 | $[0,1166;\, 0,2120]$ | 0,1545 | $[0,1255;\, 0,2220]$ | 225,87 | cd | de |
| **c** ($A^-B^-C^+$) | 70 | 0,1663 | $[0,1287;\, 0,2076]$ | 0,1450 | $[0,0980;\, 0,2115]$ | 213,36 | d | e |
| **(1)** ($A^-B^-C^-$) | 70 | 0,1440 | $[0,1083;\, 0,1800]$ | 0,1390 | $[0,0965;\, 0,1890]$ | 193,55 | d | e |

---

## 3. Pós-Hoc Pareado (28 Pares): Tukey HSD vs. Dunn (Holm) vs. Bootstrap (Holm)

- **Pares significativos em Tukey HSD:** **13 / 28**
- **Pares significativos em Dunn (Holm):** **14 / 28**
- **Pares significativos em Bootstrap (Holm):** **14 / 28**
- **Concordância Tukey HSD vs. Dunn (Holm):** **96,43% (27 de 28 pares)**

Abaixo estão todos os pares que apresentaram significância em pelo menos um dos métodos (tabela completa dos 28 pares em [tabela_posthoc_tukey_dunn_bootstrap_r70.csv](file:///home/wagner/pcc170/nova_entrega/tabela_posthoc_tukey_dunn_bootstrap_r70.csv)):

| Par | $\Delta$ Médias | Tukey $p_{\text{adj}}$ (Sig.) | Dunn $p_{\text{Holm}}$ (Sig.) | Bootstrap $p_{\text{Holm}}$ (Sig.) | Concordância Tukey/Dunn |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `ab - (1)` | $+0,1987$ | $0,0000$ (Sim) | $0,0000$ (Sim) | $0,0000$ (Sim) | Sim |
| `c - ab` | $-0,1764$ | $0,0000$ (Sim) | $0,0000$ (Sim) | $0,0000$ (Sim) | Sim |
| `ab - b` | $+0,1758$ | $0,0000$ (Sim) | $0,0000$ (Sim) | $0,0000$ (Sim) | Sim |
| `abc - (1)` | $+0,1739$ | $0,0000$ (Sim) | $0,0000$ (Sim) | $0,0000$ (Sim) | Sim |
| `abc - c` | $+0,1516$ | $0,0000$ (Sim) | $0,0000$ (Sim) | $0,0000$ (Sim) | Sim |
| `abc - b` | $+0,1510$ | $0,0000$ (Sim) | $0,0002$ (Sim) | $0,0000$ (Sim) | Sim |
| `a - (1)` | $+0,1468$ | $0,0000$ (Sim) | $0,0000$ (Sim) | $0,0000$ (Sim) | Sim |
| `bc - ab` | $-0,1341$ | $0,0003$ (Sim) | $0,0004$ (Sim) | $0,0000$ (Sim) | Sim |
| `c - a` | $-0,1244$ | $0,0010$ (Sim) | $0,0007$ (Sim) | $0,0000$ (Sim) | Sim |
| `b - a` | $-0,1239$ | $0,0011$ (Sim) | $0,0045$ (Sim) | $0,0000$ (Sim) | Sim |
| `ac - (1)` | $+0,1142$ | $0,0040$ (Sim) | $0,0031$ (Sim) | $0,0000$ (Sim) | Sim |
| `abc - bc` | $+0,1093$ | $0,0072$ (Sim) | $0,0345$ (Sim) | $0,0136$ (Sim) | Sim |
| `ac - c` | $+0,0918$ | $0,0478$ (Sim) | $0,0373$ (Sim) | $0,0384$ (Sim) | Sim |
| **`ac - ab`** | $-0,0846$ | $0,0933$ (Não) | **$0,0373$ (Sim)** | $0,0672$ (Não) | **Diverge** |
| **`ac - b`** | $+0,0913$ | $0,0506$ (Não) | $0,1357$ (Não) | **$0,0420$ (Sim)** | Sim |

---

## 4. Percepções da Comparação Paramétrica vs. Não-Paramétrica

1. **Separação clara entre dois blocos:** Todos os tratamentos com estudo alto (`ab`, `abc`, `a`) superam consistentemente os tratamentos com estudo baixo (`(1)`, `c`, `b`) tanto em média quanto em mediana e posto médio.
2. **A única divergência entre Tukey HSD e Dunn (`ac - ab`):**
   - `ab` ($A^+ B^+ C^-$) tem a maior mediana (`0,3475`) e o maior posto médio (`379,35`), enquanto `ac` ($A^+ B^- C^+$) tem mediana `0,2575` e posto médio `296,61`.
   - No teste de Dunn (baseado em postos, imune ao outlier negativo `-0,369` presente no grupo `ab`), a diferença é significativa ($p_{\text{Holm}} = 0,0373$). Já no Tukey HSD (baseado em médias e variância agrupada), o outlier puxa a média de `ab` ligeiramente para baixo, deixando o contraste em $p_{\text{adj}} = 0,0933$.
   - Isso reforça o achado da ANOVA fatorial sobre a **interação $A \times C$** e o **ganho adicional de GenAI ($B$) em baixa ansiedade ($C^-$)**.

---

## 5. Arquivos e Gráficos Gerados (`nova_entrega/`)

- **Script:** [executar_anova_kw_posthoc_bootstrap_r70.py](file:///home/wagner/pcc170/nova_entrega/executar_anova_kw_posthoc_bootstrap_r70.py)
- **JSON consolidado:** [anova_kruskal_posthoc_bootstrap_r70.json](file:///home/wagner/pcc170/nova_entrega/anova_kruskal_posthoc_bootstrap_r70.json)
- **CSVs:** [tabela_posthoc_tukey_dunn_bootstrap_r70.csv](file:///home/wagner/pcc170/nova_entrega/tabela_posthoc_tukey_dunn_bootstrap_r70.csv) · [tabela_tratamentos_cld_bootstrap_r70.csv](file:///home/wagner/pcc170/nova_entrega/tabela_tratamentos_cld_bootstrap_r70.csv)
- **Gráficos:**
  - [75_anova_tukey_hsd_28_pares.png](file:///home/wagner/pcc170/nova_entrega/figures/75_anova_tukey_hsd_28_pares.png)
  - [76_dunn_kruskal_wallis_pvalores_28_pares.png](file:///home/wagner/pcc170/nova_entrega/figures/76_dunn_kruskal_wallis_pvalores_28_pares.png)
  - [77_comparativo_tukey_vs_dunn_vs_bootstrap_28_pares.png](file:///home/wagner/pcc170/nova_entrega/figures/77_comparativo_tukey_vs_dunn_vs_bootstrap_28_pares.png)
  - [78_tratamentos_r70_medias_medianas_cld.png](file:///home/wagner/pcc170/nova_entrega/figures/78_tratamentos_r70_medias_medianas_cld.png)
