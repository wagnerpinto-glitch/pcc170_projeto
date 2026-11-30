# Comparativo Histórico do Projeto Fatorial $2^3$: $r = 10$ ($N = 80$) vs. $r = 30$ ($N = 240$)

Este relatório compara os resultados experimentais da primeira rodada (**$r = 10$ réplicas/célula, $N = 80$**) com os da nova rodada ampliada (**$r = 30$ réplicas/célula, $N = 240$**), mantendo ambos os históricos intactos para rastreabilidade científica.

---

## 1. Comparação Global dos Delineamentos

| Métrica Global | Rodada Histórica ($r = 10$) | Rodada Atual ($r = 30$) | Variação / Interpretação |
| :--- | :---: | :---: | :--- |
| **Tamanho Amostral Total ($N$)** | 80 | 240 | $+200\%$ ($3\times$ mais observações) |
| **Graus de Liberdade do Erro ($\text{GL}_{\text{erro}}$)** | 72 | 232 | $+160$ GL (maior estabilidade na estimação de $\sigma^2$) |
| **Média Global ($\bar{Y}$)** | 0,2712 | 0,2392 | Convergência para a média populacional de STEM Junior |
| **Quadrado Médio do Erro ($MS_{\text{erro}}$)** | 0,025411 | 0,026749 | Estimativa consistente da variância residual ($\hat{\sigma} \approx 0,16$) |
| **Erro Padrão do Efeito ($SE_{\text{efeito}}$)** | 0,0356 | 0,0211 | **Redução de $40,7\%$** no erro padrão ($\approx 1/\sqrt{3}$) |
| **Margem do IC 95% do Efeito** | $\pm 0,0711$ | $\pm 0,0416$ | **Ganho de precisão de $41,5\%$** nos intervalos de confiança |
| **$F$ do Modelo Global ($p$-valor)** | 3,2033 ($p = 0,0051$) | 5,8790 ($p = 2,67 \times 10^{-6}$) | Significância global muito mais robusta |
| **$R^2$ do Modelo** | 23,75% | 15,07% | Redução da superestimação amostral típica de $N$ menor |

---

## 2. Comparativo Termo a Termo da ANOVA

| Fonte de Variação | Efeito ($r=10$) | $F_0$ ($r=10$) | $p$-valor ($r=10$) | Efeito ($r=30$) | $F_0$ ($r=30$) | $p$-valor ($r=30$) | Diagnóstico Comparativo |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **A (Estudo Tradicional)** | **+0,1493** | **17,5325** | **0,000079** | **+0,1269** | **36,1128** | **7,16e-09** | **Confirmado e fortalecido** ($F$ dobrou; único efeito robusto) |
| **B (Uso de GenAI)** | +0,0204 | 0,3259 | 0,5698 | +0,0312 | 2,1905 | 0,1402 | Permanece não significativo a $\alpha = 0,05$ |
| **AB (Estudo x GenAI)** | +0,0552 | 2,3939 | 0,1262 | +0,0096 | 0,2074 | 0,6492 | Tendência aparente em $r=10$ **dissipou-se com $r=30$** |
| **C (Ansiedade)** | +0,0202 | 0,3212 | 0,5727 | +0,0118 | 0,3132 | 0,5763 | Estável e não significativo |
| **AC (Estudo x Ansiedade)** | -0,0134 | 0,1413 | 0,7081 | -0,0269 | 1,6252 | 0,2036 | Permanece não significativo |
| **BC (GenAI x Ansiedade)** | -0,0452 | 1,6080 | 0,2089 | +0,0093 | 0,1961 | 0,6583 | Sinal negativo em $r=10$ **era ruído amostral** |
| **ABC (Interação Tríplice)** | +0,0113 | 0,1005 | 0,7521 | +0,0150 | 0,5081 | 0,4767 | Estável e não significativo |

---

## 3. Lições Estatísticas da Ampliação Amostral ($r=10 \to r=30$)

1. **Consolidação da Conclusão Principal:** O **Estudo Tradicional (Fator A)** manteve magnitude expressiva ($+0,1269$ pontos de $\Delta\text{GPA}$) e teve sua estatística $F$ elevada de $17,53$ para $36,11$, reduzindo a incerteza do efeito para $\pm 0,0416$.
2. **Eliminação de Falsos Sinais de Interação:** Na rodada com $r=10$, as interações $A \times B$ ($+0,0552$, $p = 0,126$) e $B \times C$ ($-0,0452$, $p = 0,209$) sugeriam possíveis sinergias ou penalidades. Ao triplicar a amostra para $r=30$, ambos os efeitos convergiram para próximo de zero ($+0,0096$ e $+0,0093$, com $p > 0,64$), demonstrando na prática como amostras maiores evitam interpretações espúrias de ruído experimental.
3. **Visualização Comparativa:** Consulte [57_comparativo_r10_vs_r30_efeitos_ic95.png](file:///home/wagner/pcc170/nova_entrega/figures/57_comparativo_r10_vs_r30_efeitos_ic95.png) para observar o estreitamento dos intervalos de confiança de $95\%$ entre as duas rodadas.

---

## 4. Rastreabilidade dos Arquivos Preservados vs. Novos

- **Histórico ($r = 10$, $N = 80$):**
  - Script: [executar_projeto_fatorial_2k_r10.py](file:///home/wagner/pcc170/nova_entrega/executar_projeto_fatorial_2k_r10.py)
  - Dados e Tabelas: [amostra_experimental_80_alunos.csv](file:///home/wagner/pcc170/nova_entrega/amostra_experimental_80_alunos.csv), [tabela_anova_projeto_fatorial_2k_r10.csv](file:///home/wagner/pcc170/nova_entrega/tabela_anova_projeto_fatorial_2k_r10.csv), [tabela_tratamentos_projeto_fatorial_2k_r10.csv](file:///home/wagner/pcc170/nova_entrega/tabela_tratamentos_projeto_fatorial_2k_r10.csv), [projeto_fatorial_2k_r10_resultados.json](file:///home/wagner/pcc170/nova_entrega/projeto_fatorial_2k_r10_resultados.json)
  - Relatório: [PLANO_E_RESULTADOS_PROJETO_FATORIAL_2k_r10.md](file:///home/wagner/pcc170/nova_entrega/PLANO_E_RESULTADOS_PROJETO_FATORIAL_2k_r10.md)
  - Gráficos: `47_` a `51_` em `figures/`
- **Nova Rodada ($r = 30$, $N = 240$):**
  - Script: [executar_projeto_fatorial_2k_r30.py](file:///home/wagner/pcc170/nova_entrega/executar_projeto_fatorial_2k_r30.py)
  - Dados e Tabelas: [amostra_experimental_240_alunos.csv](file:///home/wagner/pcc170/nova_entrega/amostra_experimental_240_alunos.csv), [tabela_anova_projeto_fatorial_2k_r30.csv](file:///home/wagner/pcc170/nova_entrega/tabela_anova_projeto_fatorial_2k_r30.csv), [tabela_tratamentos_projeto_fatorial_2k_r30.csv](file:///home/wagner/pcc170/nova_entrega/tabela_tratamentos_projeto_fatorial_2k_r30.csv), [projeto_fatorial_2k_r30_resultados.json](file:///home/wagner/pcc170/nova_entrega/projeto_fatorial_2k_r30_resultados.json)
  - Relatórios: [PLANO_E_RESULTADOS_PROJETO_FATORIAL_2k_r30.md](file:///home/wagner/pcc170/nova_entrega/PLANO_E_RESULTADOS_PROJETO_FATORIAL_2k_r30.md) e [COMPARATIVO_HISTORICO_FATORIAL_r10_vs_r30.md](file:///home/wagner/pcc170/nova_entrega/COMPARATIVO_HISTORICO_FATORIAL_r10_vs_r30.md)
  - Gráficos: `52_` a `57_` em `figures/`
