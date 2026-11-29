# Relatório Complementar: Análise de Variância e Amplitude para o Experimento Fatorial $2^k \times r$

Este documento acrescenta formalmente a **Variância Amostral ($s^2$)**, a **Amplitude Total ($Range = \text{Máx} - \text{Mín}$)**, a **Amplitude Interquartil ($IQR = Q3 - Q1$)** e o **Coeficiente de Variação ($CV\%$)** para todas as variáveis do experimento na subpopulação de estudantes **STEM Junior ($N = 3.279$)**.

---

## 1. Variância e Amplitude Globais dos Fatores e da Variável de Resposta

| Variável / Papel no Experimento | Média ($\mu$) | Mediana ($\tilde{x}$) | Variância Amostral ($s^2$) | Desvio Padrão ($s$) | Mínimo | Máximo | Amplitude Total ($Range$) | Amplitude Interquartil ($IQR$) | Coef. de Variação ($CV\%$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Delta GPA ($Y$ - Resposta)** | 0,2404 | 0,2400 | **0,0373** | 0,1932 | -0,8530 | 0,8850 | **1,7380** | **0,2420** | 80,39% |
| **Estudo Tradicional (Fator A)** | 11,0380 h | 10,9100 h | **27,9689** | 5,2886 h | 1,0000 h | 29,7500 h | **28,7500 h** | **7,1450 h** | 47,91% |
| **Uso de GenAI (Fator B)** | 10,4197 h | 7,4600 h | **93,2046** | 9,6543 h | 0,0000 h | 40,0000 h | **40,0000 h** | **11,6500 h** | 92,65% |
| **Ansiedade em Exames (Fator C)**| 4,4218 | 4,0000 | **4,9670** | 2,2287 | 1,0000 | 10,0000 | **9,0000** | **3,0000** | 50,40% |

### Análise dos Fatores Globais:
1. **Fator B (GenAI) exibe a Maior Dispersão Relativa e Absoluta:**
   - A variância do uso de IA ($s^2 = 93,20$) é **mais de 3 vezes superior** à do estudo tradicional ($s^2 = 27,97$), com um Coeficiente de Variação de $92,65\%$ e Amplitude Total de $40\text{ h/sem}$. Isso decorre da coexistência de estudantes que quase não usam IA ($0$ a $3\text{ h}$) com usuários intensivos ($> 20\text{ h}$).
2. **Estudo Tradicional (Fator A) possui Estabilidade Moderada:**
   - O desvio padrão é de $5,29\text{ h}$ e o $IQR$ é de $7,15\text{ h}$, evidenciando um hábito de estudo mais regular entre os alunos de exatas.
3. **Delta GPA ($Y$):**
   - Apresenta variância de $0,0373$ ($s = 0,1932$) e amplitude total de $1,7380$ (de $-0,8530$ a $+0,8850$). Apesar da amplitude total ampla gerada por alguns poucos *outliers* de grande queda ou grande ascensão, **50% de todos os estudantes situam-se em uma faixa estreita ($IQR = 0,2420$)**, confirmando a alta concentração da resposta.

---

## 2. Variância e Amplitude de Delta GPA nos 8 Tratamentos Fatoriais ($2^3$)

Abaixo avalia-se a resposta $Y$ dentro de cada uma das 8 células experimentais, cruzando os níveis $(-)$ e $(+)$ de $A$ (Estudo), $B$ (GenAI) e $C$ (Ansiedade):

| Tratamento ($A, B, C$) | Réplicas ($r$) | Média ($\bar{Y}$) | Mediana | Variância Amostral ($s_i^2$) | Desvio Padrão ($s_i$) | Mínimo | Máximo | Amplitude Total ($Range$) | Amplitude Interquartil ($IQR$) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`A(-) B(-) C(-)`** | 356 | 0,1726 | 0,1635 | **0,0289** | 0,1700 | -0,3370 | 0,6730 | **1,0100** | 0,2270 |
| **`A(-) B(-) C(+)`** | 396 | 0,1717 | 0,1750 | **0,0285** | 0,1688 | -0,3090 | 0,7150 | **1,0240** | 0,2230 |
| **`A(-) B(+) C(-)`** | 244 | 0,2009 | 0,1985 | **0,0357** | 0,1891 | -0,8530 | 0,7080 | **1,5610** | 0,2410 |
| **`A(-) B(+) C(+)`** | 643 | 0,1816 | 0,1930 | **0,0459** *(Maior)* | 0,2142 | -0,7190 | 0,7480 | **1,4670** | 0,2770 |
| **`A(+) B(-) C(-)`** | 376 | 0,2822 | 0,2780 | **0,0271** *(Menor)* | 0,1645 | -0,1560 | 0,8850 | **1,0410** | 0,2190 |
| **`A(+) B(-) C(+)`** | 511 | 0,2989 | 0,2880 | **0,0282** | 0,1680 | -0,1420 | 0,8690 | **1,0110** | 0,2220 |
| **`A(+) B(+) C(-)`** | 237 | **0,3157** | 0,3110 | **0,0334** | 0,1827 | -0,3690 | 0,7730 | **1,1420** | 0,2370 |
| **`A(+) B(+) C(+)`** | 516 | **0,3084** | 0,3095 | **0,0351** | 0,1872 | -0,3440 | 0,8520 | **1,1960** | 0,2440 |

---

## 3. Testes Estatísticos de Homocedasticidade (Homogeneidade de Variâncias)

Para a correta condução do modelo linear do projeto fatorial, testou-se se as variâncias dentro dos 8 tratamentos podem ser consideradas estatisticamente homogêneas:
- **Teste de Levene (robusto contra não-normalidade):** $W = 4,5104$, $p = 5,14 \times 10^{-5}$.
- **Teste de Bartlett (sensível à normalidade):** $B = 59,9665$, $p = 1,53 \times 10^{-10}$.

### Diagnóstico de Variância e Amplitudes no Experimento:
1. **Onde ocorre a maior variabilidade?**
   - O tratamento com **maior variância e maior amplitude** é o **`A(-) B(+) C(+)`** ($s^2 = 0,0459$; $Range = 1,4670$), seguido por **`A(-) B(+) C(-)`** ($s^2 = 0,0357$; $Range = 1,5610$).
   - **Interpretação:** Quando o aluno estuda pouco individualmente ($A^-$) e depende muito de IA ($B^+$), o resultado torna-se **altamente imprevisível e instável**: alguns alunos conseguem tirar proveito da ferramenta enquanto outros têm quedas drásticas no GPA (atingindo mínimos de $-0,8530$).
2. **Onde ocorre a maior previsibilidade (menor variância)?**
   - Os tratamentos com **menor variância** são **`A(+) B(-) C(-)`** ($s^2 = 0,0271$) e **`A(+) B(-) C(+)`** ($s^2 = 0,0282$).
   - O estudo tradicional atua como uma **âncora estabilizadora**, reduzindo a dispersão dos resultados e garantindo que mesmo os casos de desempenho inferior permaneçam com quedas muito reduzidas (mínimo de apenas $-0,1420$).
3. **Robustez dos F-tests na ANOVA:**
   - Embora o teste de Levene aponte diferenças estatisticamente significantes (dado o grande poder amostral com $N = 3.279$), a razão entre a maior variância ($0,0459$) e a menor variância ($0,0271$) é de apenas **$1,69$**. Pela regra clássica de Montgomery e Box (onde razões $s^2_{\max} / s^2_{\min} < 3$ a $4$ são consideradas seguras), a ANOVA do projeto fatorial permanece altamente confiável.

---

## 4. Novos Gráficos Gerados em `figures/`

- [29_variancia_amostral_8_tratamentos.png](file:///home/wagner/pcc170/nova_entrega/figures/29_variancia_amostral_8_tratamentos.png): Gráfico de barras destacando a variância amostral ($s^2$) em cada tratamento contra a variância global *pooled*.
- [30_amplitude_total_vs_iqr_8_tratamentos.png](file:///home/wagner/pcc170/nova_entrega/figures/30_amplitude_total_vs_iqr_8_tratamentos.png): Gráfico comparativo pareado entre a Amplitude Total e a Amplitude Interquartil ($IQR$) nos 8 tratamentos.
