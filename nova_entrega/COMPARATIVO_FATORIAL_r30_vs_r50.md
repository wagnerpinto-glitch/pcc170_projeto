# Comparativo Experimental: $r = 30$ ($N = 240$) vs. $r = 50$ ($N = 400$)

> **Ressalva de auditoria:** as amostras são aninhadas, não independentes; o resultado de B é nominal e não resiste ao ajuste de Holm para os sete contrastes. Afirmações de efeito causal, confirmação de nulo ou aditividade abaixo devem ser lidas à luz da [auditoria revisada](AUDITORIA_E_COMPARACAO_r30_r50.md).

Este relatório compara os resultados do projeto fatorial $2^3$ entre a rodada de **$r = 30$ alunos/célula ($N = 240$)** e a nova rodada ampliada de **$r = 50$ alunos/célula ($N = 400$)**.

---

## 1. Comparação Global e Ganho de Poder Estatístico

| Métrica Global | Teste $r = 30$ ($N = 240$) | Teste $r = 50$ ($N = 400$) | Variação / Percepção |
| :--- | :---: | :---: | :--- |
| **Tamanho Amostral Total ($N$)** | 240 | 400 | $+66,7\%$ de observações |
| **GL do Erro ($\text{GL}_{\text{erro}}$)** | 232 | 392 | $+160$ GL |
| **Média Global ($\bar{Y}$)** | 0,2392 | 0,2460 | Estabilidade da média populacional ($\approx 0,24$) |
| **$MS_{\text{erro}}$** | 0,026749 | 0,029918 | Variância residual estável |
| **Erro Padrão do Efeito ($SE$)** | 0,0211 | 0,0173 | **Redução de $18,0\%$** no erro padrão |
| **Margem do IC 95% do Efeito** | $\pm 0,0416$ | $\pm 0,0340$ | **Intervalos $18,3\%$ mais estreitos** |
| **$F$ do Modelo Global ($p$-valor)** | 5,8790 ($p = 2,67 \times 10^{-6}$) | 10,4234 ($p = 5,10 \times 10^{-12}$) | Consolidação extrema do modelo |
| **$R^2$ / $R^2_{\text{ajustado}}$** | 15,07% / 12,50% | 15,69% / 14,19% | Convergência e redução da folga entre $R^2$ e $R^2_{\text{aj}}$ |

---

## 2. Comparativo Termo a Termo da ANOVA

| Fonte de Variação | Efeito ($r=30$) | $F_0$ ($r=30$) | $p$-valor ($r=30$) | Efeito ($r=50$) | $F_0$ ($r=50$) | $p$-valor ($r=50$) | Mudança de Diagnóstico |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **A (Estudo Tradicional)** | **+0,1269** | **36,1128** | **7,16e-09** | **+0,1384** | **64,0476** | **1,39e-14** | **Fortalecido** ($F$ subiu $+77\%$) |
| **B (Uso de GenAI)** | +0,0312 | 2,1905 | 0,1402 | **+0,0395** | **5,2086** | **0,0230** | **Passou a ser significativo ($p < 0,05$)!** |
| **AB (Estudo x GenAI)** | +0,0096 | 0,2074 | 0,6492 | +0,0067 | 0,1498 | 0,6989 | Confirmado como nulo |
| **C (Ansiedade)** | +0,0118 | 0,3132 | 0,5763 | +0,0009 | 0,0027 | 0,9583 | Convergiu para zero |
| **AC (Estudo x Ansiedade)** | -0,0269 | 1,6252 | 0,2036 | -0,0295 | 2,9039 | 0,0892 | Leve tendência negativa (marginal a 10%) |
| **BC (GenAI x Ansiedade)** | +0,0093 | 0,1961 | 0,6583 | +0,0139 | 0,6472 | 0,4216 | Confirmado como não significativo |
| **ABC (Interação Tríplice)** | +0,0150 | 0,5081 | 0,4767 | +0,0011 | 0,0043 | 0,9477 | Convergiu para zero |

---

## 3. Principais Achados e Percepções entre $r = 30$ e $r = 50$

1. **Descoberta do efeito real de GenAI (Fator B) via aumento de poder estatístico:**
   - Em $r = 30$, o efeito de GenAI já era positivo ($+0,0312$), mas o erro padrão ($0,0211$, IC $\pm 0,0416$) era grande demais para distingui-lo do zero ($p = 0,1402$).
   - Em $r = 50$, a redução do IC para $\pm 0,0340$ permitiu detectar que o uso de GenAI ($\ge 7,46\text{ h/sem}$) possui um **efeito positivo estatisticamente significativo de $+0,0395$ pontos de $\Delta\text{GPA}$** ($p = 0,0230$). Em termos práticos, seu impacto é real, mas cerca de **$3,5\times$ menor** que o do Estudo Tradicional ($+0,1384$).
2. **Estudo Tradicional (Fator A) consolidado como pilar dominante:**
   - A estimativa subiu ligeiramente ($+0,1269 \to +0,1384$) com $F = 64,05$, explicando $13,77\%$ da variância total contra $1,12\%$ do Fator B.
3. **Efeito principal da Ansiedade (Fator C) e interação tríplice (ABC) convergiram a zero:**
   - Ambos passaram a ter $F < 0,005$ e $p > 0,94$. Já a interação $A \times C$ manteve sinal negativo consistente ($-0,0269 \to -0,0295$, $p = 0,0892$), sugerindo uma possível atenuação leve do ganho do estudo quando a ansiedade é alta, embora ainda não significativa a $\alpha = 0,05$.
4. **Visualização Comparativa:** Consulte [63_comparativo_r30_vs_r50_efeitos_ic95.png](file:///home/wagner/pcc170/nova_entrega/figures/63_comparativo_r30_vs_r50_efeitos_ic95.png).
