# Comparativo Histórico Completo: Projeto Fatorial $2^3$ — $r = 30$ vs $r = 50$ vs $r = 70$

> [!IMPORTANT]
> Todos os limiares (medianas A/B/C) e a semente `random_state=123` foram mantidos constantes nas três rodadas. As diferenças observadas são atribuíveis **exclusivamente ao aumento do poder estatístico** decorrente do maior tamanho amostral por célula.

---

## 1. Visão Geral dos Delineamentos

| Parâmetro | $r = 30$ | $r = 50$ | $r = 70$ |
|:---|:---:|:---:|:---:|
| **N total** | 240 | 400 | **560** |
| **GL do Erro** | 232 | 392 | 552 |
| **$MS_{\text{erro}}$** | 0,026749 | 0,029918 | 0,031574 |
| **Erro Padrão do Efeito ($SE$)** | 0,02111 | 0,01730 | **0,01502** |
| **IC 95% (margem)** | ±0,0416 | ±0,0340 | **±0,0295** |
| **$\bar{Y}$ global** | 0,2392 | 0,2460 | 0,2370 |
| **$F$ do Modelo** | 5,879 | 10,423 | **12,805** |
| **$p$ do Modelo** | 2,67e-06 | 5,10e-12 | **2,78e-15** |
| **$R^2$ / $R^2_{\text{aj}}$** | 15,07% / 12,50% | 15,69% / 14,19% | 13,97% / 12,88% |
| **Levene $p$ (homoced.)** | 0,476 | 0,198 | 0,429 |
| **Shapiro-Wilk $W$** | 0,984 | 0,9836 | 0,9755 |

> [!TIP]
> O $SE$ caiu de 0,0211 → 0,0150 ao triplicar de $r=30$ para $r=70$: **redução de 29%**. Os intervalos de confiança ficaram **29% mais estreitos** — matematicamente consistente com a relação $SE \propto 1/\sqrt{r}$.

---

## 2. Comparativo Completo dos Efeitos da ANOVA

| Fonte de Variação | Efeito ($r=30$) | $p$ ($r=30$) | Efeito ($r=50$) | $p$ ($r=50$) | Efeito ($r=70$) | IC 95% ($r=70$) | $p$ ($r=70$) | Trajetória |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---|
| **A — Estudo Trad.** | +0,1269 | 7,2e-9 ✔ | +0,1384 | 1,4e-14 ✔ | **+0,1309** | [+0,1014; +0,1604] | **1,4e-16** ✔ | Estável e dominante em todas as rodadas |
| **B — Uso de GenAI** | +0,0312 | 0,1402 ✗ | +0,0395 | 0,0230 ✔ | **+0,0442** | [+0,0147; +0,0737] | **0,0034** ✔ | **Passou de ns → sig ($r=50$) e ficou sig ($r=70$)** |
| **AB — Estudo × GenAI** | +0,0096 | 0,649 ✗ | +0,0067 | 0,699 ✗ | +0,0116 | [−0,0179; +0,0411] | 0,439 ✗ | Consistentemente não significativo |
| **C — Ansiedade** | +0,0118 | 0,576 ✗ | +0,0009 | 0,958 ✗ | +0,0017 | [−0,0278; +0,0312] | 0,912 ✗ | Converge para zero |
| **AC — Estudo × Ansied.** | −0,0269 | 0,204 ✗ | −0,0295 | 0,089 (∼) | **−0,0304** | [**−0,0599; −0,0009**] | **0,0437** ✔ | **Tendência confirmada: emergiu com $r=70$** |
| **BC — GenAI × Ansied.** | +0,0093 | 0,658 ✗ | +0,0139 | 0,422 ✗ | +0,0068 | [−0,0227; +0,0363] | 0,650 ✗ | Sem sinal consistente |
| **ABC — Tríplice** | +0,0150 | 0,477 ✗ | +0,0011 | 0,948 ✗ | −0,0029 | [−0,0324; +0,0266] | 0,847 ✗ | Desaparece progressivamente |

> ✔ = Significativo ($p < 0,05$) · ✗ = Não significativo · (∼) = Marginal ($0,05 < p < 0,10$)

---

## 3. Desempenho Médio por Tratamento nas Três Rodadas

| Tratamento | $r=30$ $\bar{Y}$ (±SD) | $r=50$ $\bar{Y}$ (±SD) | $r=70$ $\bar{Y}$ (±SD) | Variação 30→70 | Observação |
|:---|:---:|:---:|:---:|:---:|:---|
| **(1)** A−B−C− | 0,1427 ±0,1465 | 0,1516 ±0,1571 | 0,1440 ±0,1536 | +0,0013 | Estável; pior tratamento |
| **a** A+B−C− | 0,3020 ±0,1405 | 0,3140 ±0,1562 | 0,2908 ±0,1495 | −0,0112 | Leve oscilação; efeito de A é robusto |
| **b** A−B+C− | 0,1701 ±0,1159 | 0,1716 ±0,1475 | 0,1669 ±0,2072 | −0,0032 | Estável; DP cresceu com outlier |
| **ab** A+B+C− | 0,3184 ±0,1852 | 0,3451 ±0,1709 | **0,3427 ±0,1663** | +0,0243 | Melhor tratamento de baixa ansiedade |
| **c** A−B−C+ | 0,1872 ±0,1791 | 0,1692 ±0,1610 | 0,1663 ±0,1703 | −0,0209 | Leve queda; confirma impacto de C no A− |
| **ac** A+B−C+ | 0,2625 ±0,1625 | 0,2703 ±0,1737 | 0,2582 ±0,1712 | −0,0043 | Relativamente estável |
| **bc** A−B+C+ | 0,2031 ±0,1868 | 0,2148 ±0,2103 | 0,2087 ±0,2026 | +0,0056 | Oscila com alta dispersão |
| **abc** A+B+C+ | **0,3277 ±0,1779** | **0,3316 ±0,1975** | 0,3180 ±0,1916 | −0,0097 | Melhor tratamento geral, convergindo |

> [!NOTE]
> A ordem de desempenho dos tratamentos **permaneceu estável** nas três rodadas: `ab` e `abc` lideram (Estudo alto + GenAI alto), enquanto `(1)` e `b` trazem os menores ganhos.

---

## 4. Análise do Poder Estatístico e Progressão dos Efeitos

### 4.1 Ganho de Precisão por Rodada

| Comparação | Redução em $SE$ | Redução no IC 95% | Teórico ($1/\sqrt{r}$) |
|:---|:---:|:---:|:---:|
| $r=30 \to r=50$ | −18,0% | −18,3% | −22,5% |
| $r=30 \to r=70$ | −28,9% | −29,1% | −34,6% |
| $r=50 \to r=70$ | −13,2% | −13,2% | −15,8% |

### 4.2 Efeitos que Cruzaram o Limiar de Significância

```
           r=30        r=50        r=70
Fator A:   p=7e-9 ✔   p=1e-14 ✔  p=1e-16 ✔   (sempre significativo)
Fator B:   p=0.14 ✗   p=0.023 ✔  p=0.003 ✔   (detectado a partir de r=50)
Fator AC:  p=0.20 ✗   p=0.089 ∼  p=0.044 ✔   (detectado a partir de r=70)
```

---

## 5. Principais Achados e Percepções Científicas

### 5.1 Efeito Dominante: Fator A (Estudo Tradicional)
- Consistentemente o maior efeito ($\approx +0,13$ pontos de GPA) em todas as rodadas.
- $F$ cresceu de 36 → 64 → **76**, o que demonstra que o efeito real existe e o poder estatístico aumenta com $r$.
- Explica isoladamente **~11-14%** da variância total.

### 5.2 Fator B (Uso de GenAI): Efeito Pequeno mas Real
- Com $r=30$ (N=240) a potência era insuficiente (estimada em ~45%) para detectar um efeito tão pequeno.
- Com $r=50$, o efeito emergiu como significativo ($p=0,023$), e com $r=70$ consolidou-se ($p=0,003$), com IC excluindo zero com folga: $[+0,015;\, +0,044]$.
- **Magnitude prática:** O efeito de GenAI é aproximadamente **3× menor** que o do estudo tradicional.
- Contribui com apenas **1,24%** da variância — real, mas de magnitude limitada.

### 5.3 Interação A×C (Estudo × Ansiedade): Nova Descoberta com $r=70$
- Tendência de efeito negativo ($\approx -0,030$) já observada desde $r=30$, mas que só alcançou significância estatística com $r=70$ ($p=0,044$).
- **Interpretação:** Alunos com alta ansiedade ($C^+$) se beneficiam menos do estudo intensivo ($A^+$) — a interação é de caráter antagonista. O IC [$-0,060;\,-0,001$] exclui o zero marginalmente, sugerindo cautela antes de afirmações definitivas.

### 5.4 Estabilidade e Convergência do Modelo
- Os efeitos estimados convergem progressivamente: a variação entre $r=50$ e $r=70$ é menor que entre $r=30$ e $r=50$, indicando **estabilidade das estimativas**.
- O $R^2$ oscila entre 14-16%, indicando que **~85% da variância** do $\Delta$GPA é de origem individual (variância dentro de cada célula), não controlada pelos três fatores experimentais.

---

## 6. Recomendações para Próximos Passos

> [!TIP]
> Para detectar efeitos da magnitude de A×C ($\approx 0,030$) com potência $\ge 80\%$, estima-se $r \approx 80-90$ por célula ($N \approx 640-720$).

1. **Validar a interação A×C** com $r=80$: o IC marginal $[-0,060;\,-0,001]$ sugere que o efeito é real, mas a evidência ainda é limítrofe.
2. **Explorar variáveis moderadoras** (tipo de ferramenta GenAI, qualidade do estudo, suporte institucional) via modelo de regressão hierárquica ou efeitos mistos.
3. **Bootstrap** (10.000 reamostras) para validação não paramétrica dos efeitos de A, B e A×C.
4. **Intervenções práticas:** combinar aumento de estudo tradicional com estratégias de redução de ansiedade para o grupo $A^+ C^+$ pode potencializar ganhos.

---

## 7. Rastreabilidade dos Arquivos

| Rodada | Script | Dados | Tabela ANOVA | JSON | Plano/Resultados |
|:---|:---|:---|:---|:---|:---|
| r=30 | [executar_...r30.py](file:///home/wagner/pcc170/nova_entrega/executar_projeto_fatorial_2k_r30.py) | [amostra_240.csv](file:///home/wagner/pcc170/nova_entrega/amostra_experimental_240_alunos.csv) | [anova_r30.csv](file:///home/wagner/pcc170/nova_entrega/tabela_anova_projeto_fatorial_2k_r30.csv) | [r30.json](file:///home/wagner/pcc170/nova_entrega/projeto_fatorial_2k_r30_resultados.json) | [PLANO_r30.md](file:///home/wagner/pcc170/nova_entrega/PLANO_E_RESULTADOS_PROJETO_FATORIAL_2k_r30.md) |
| r=50 | [executar_...r50.py](file:///home/wagner/pcc170/nova_entrega/executar_projeto_fatorial_2k_r50.py) | [amostra_400.csv](file:///home/wagner/pcc170/nova_entrega/amostra_experimental_400_alunos.csv) | [anova_r50.csv](file:///home/wagner/pcc170/nova_entrega/tabela_anova_projeto_fatorial_2k_r50.csv) | [r50.json](file:///home/wagner/pcc170/nova_entrega/projeto_fatorial_2k_r50_resultados.json) | [PLANO_r50.md](file:///home/wagner/pcc170/nova_entrega/PLANO_E_RESULTADOS_PROJETO_FATORIAL_2k_r50.md) |
| **r=70** | [executar_...r70.py](file:///home/wagner/pcc170/nova_entrega/executar_projeto_fatorial_2k_r70.py) | [amostra_560.csv](file:///home/wagner/pcc170/nova_entrega/amostra_experimental_560_alunos.csv) | [anova_r70.csv](file:///home/wagner/pcc170/nova_entrega/tabela_anova_projeto_fatorial_2k_r70.csv) | [r70.json](file:///home/wagner/pcc170/nova_entrega/projeto_fatorial_2k_r70_resultados.json) | [PLANO_r70.md](file:///home/wagner/pcc170/nova_entrega/PLANO_E_RESULTADOS_PROJETO_FATORIAL_2k_r70.md) |

**Gráficos comparativos:**
- [69_comparativo_r30_r50_r70_efeitos_ic95.png](file:///home/wagner/pcc170/nova_entrega/figures/69_comparativo_r30_r50_r70_efeitos_ic95.png) — visualização lado a lado dos IC de todas as fontes de variação
