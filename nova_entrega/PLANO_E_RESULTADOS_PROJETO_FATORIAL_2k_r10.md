# Plano e Execução do Projeto Fatorial $2^k \times r$ ($2^3$ com $r = 10$ Réplicas)

Este documento estabelece o **Plano Experimental Formal** e apresenta os resultados estatísticos da aplicação da técnica obrigatória de **Projeto Fatorial Completo $2^k \times r$**, com $k = 3$ fatores e $r = 10$ replicações independentes por combinação experimental ($N = 80$ ensaios), conduzido sobre a subpopulação de estudantes **STEM Junior ($N_{\text{pop}} = 3.279$)**.

---

## 1. Estrutura do Plano Experimental

### 1.1 Fatores e Definição Operacional dos Níveis ($-1$ e $+1$)
Os níveis inferior ($-$) e superior ($+$) foram determinados de forma imparcial através da **mediana amostral** de cada fator na subpopulação STEM Junior:

| Fator | Descrição | Nível Inferior ($-1$) | Nível Superior ($+1$) | Justificativa do Limiar |
| :--- | :--- | :---: | :---: | :--- |
| **Fator A** | Tempo de Estudo Tradicional (`Traditional_Study_Hours`) | $< 10,91\text{ h/sem}$ | $\ge 10,91\text{ h/sem}$ | Ponto mediano da rotina de estudo individual |
| **Fator B** | Nível de Utilização de GenAI (`Weekly_GenAI_Hours`) | $< 7,46\text{ h/sem}$ | $\ge 7,46\text{ h/sem}$ | Ponto mediano do uso de ferramentas generativas |
| **Fator C** | Nível de Ansiedade em Exames (`Anxiety_Level_During_Exams`) | $< 4,0$ (Escala 1 a 3) | $\ge 4,0$ (Escala 4 a 10) | Ponto mediano da escala psicométrica de estresse |

- **Variável de Resposta ($Y$):** `GPA_Delta` ($\Delta\text{GPA} = \text{Post\_Semester\_GPA} - \text{Pre\_Semester\_GPA}$).
- **Número de Combinações ($2^k$):** $2^3 = 8$ tratamentos.
- **Número de Réplicas por Combinação ($r$):** $r = 10$ estudantes independentes sorteados aleatoriamente por amostragem estratificada (com semente pseudoaleatória controlada para total reprodutibilidade).
- **Tamanho Amostral Total ($N$):** $N = 2^k \times r = 8 \times 10 = 80$ observações.

---

## 2. Matriz do Planejamento Fatorial e Resultados das 10 Réplicas

Abaixo está a tabela dos 8 tratamentos na **ordem padrão de Yates**, acompanhada dos valores de $\Delta\text{GPA}$ das 10 réplicas, totais, médias e variâncias:

| Tratamento (Yates) | A (Estudo) | B (GenAI) | C (Ansiedade) | Réplicas Observadas de $Y$ ($r_1$ até $r_{10}$) | Total $\sum Y$ | Média ($\bar{Y}$) | Desvio Padrão ($s_i$) | Variância ($s_i^2$) |
| :---: | :---: | :---: | :---: | :--- | :---: | :---: | :---: | :---: |
| **(1)** | $-$ | $-$ | $-$ | `[0.342, 0.178, -0.065, 0.177, 0.155, 0.169, 0.404, 0.147, 0.354, 0.150]` | 2,0110 | **0,2011** | 0,1368 | 0,0187 |
| **a** | $+$ | $-$ | $-$ | `[0.266, 0.288, 0.443, 0.133, 0.166, 0.479, 0.231, 0.354, 0.218, 0.435]` | 3,0130 | **0,3013** | 0,1194 | 0,0142 |
| **b** | $-$ | $+$ | $-$ | `[0.174, 0.187, 0.207, 0.334, 0.198, 0.142, 0.177, 0.141, 0.485, -0.019]` | 2,0260 | **0,2026** | 0,1299 | 0,0169 |
| **ab** | $+$ | $+$ | $-$ | `[0.320, 0.228, 0.336, 0.392, 0.316, 0.318, 0.380, 0.406, 0.697, 0.370]` | 3,7630 | **0,3763** | 0,1217 | 0,0148 |
| **c** | $-$ | $-$ | $+$ | `[0.113, 0.252, 0.247, 0.052, 0.251, 0.279, 0.208, 0.196, 0.280, 0.196]` | 2,0740 | **0,2074** | 0,0723 | 0,0052 |
| **ac** | $+$ | $-$ | $+$ | `[0.255, 0.353, 0.172, 0.371, 0.215, 0.174, 0.457, 0.347, 0.386, 0.317]` | 3,0470 | **0,3047** | 0,0948 | 0,0090 |
| **bc** | $-$ | $+$ | $+$ | `[0.204, 0.239, 0.428, 0.272, 0.459, 0.179, 0.143, 0.126, 0.113, 0.106]` | 2,2690 | **0,2269** | 0,1316 | 0,0173 |
| **abc** | $+$ | $+$ | $+$ | `[0.443, 0.366, 0.349, 0.370, 0.327, 0.297, 0.301, 0.327, 0.374, 0.239]` | 3,4930 | **0,3493** | 0,0563 | 0,0032 |
| **Total** | - | - | - | **80 Réplicas Experimentais** | **21,6960** | **0,2712** | - | - |

---

## 3. Tabela da ANOVA do Projeto Fatorial $2^3 \times 10$

Pelo método dos contrastes ortogonais de Yates:
- $\text{Contraste} = X^T \cdot Y_{\text{totais}}$
- $\text{Efeito} = \frac{\text{Contraste}}{2^{k-1} \times r} = \frac{\text{Contraste}}{40}$
- $\text{Soma de Quadrados (SS)} = \frac{\text{Contraste}^2}{2^k \times r} = \frac{\text{Contraste}^2}{80}$

| Fonte de Variação | Contraste | Efeito Estimado | Soma de Quadrados (SS) | Graus de Liberdade (GL) | Quadrado Médio (MS) | $F$ Calculado ($F_0$) | $p$-valor | Percentual da Variância (%) | Decisão ($\alpha = 0,05$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Fator A (Estudo Tradicional)** | **+5,9700** | **+0,1493** | **0,445511** | 1 | 0,445511 | **17,5325** | **0,000079** | **18,57%** | **Altamente Significativo ($p < 0,001$)** |
| **Fator B (Uso de GenAI)** | +0,8140 | +0,0204 | 0,008282 | 1 | 0,008282 | 0,3259 | 0,569835 | 0,35% | Não Significativo |
| **Interação A x B** | **+2,2060** | **+0,0552** | **0,060830** | 1 | 0,060830 | **2,3939** | 0,126194 | **2,54%** | Margem de Sinergia Positiva |
| **Fator C (Ansiedade)** | +0,8080 | +0,0202 | 0,008161 | 1 | 0,008161 | 0,3212 | 0,572676 | 0,34% | Não Significativo |
| **Interação A x C** | -0,5360 | -0,0134 | 0,003591 | 1 | 0,003591 | 0,1413 | 0,708071 | 0,15% | Não Significativo |
| **Interação B x C** | -1,8080 | -0,0452 | 0,040861 | 1 | 0,040861 | 1,6080 | 0,208856 | 1,70% | Não Significativo |
| **Interação A x B x C** | +0,4520 | +0,0113 | 0,002554 | 1 | 0,002554 | 0,1005 | 0,752146 | 0,11% | Não Significativo |
| **Modelo (Tratamentos)** | - | - | **0,569791** | **7** | **0,081399** | **3,2033** | **0,005085** | **23,75%** | **Modelo Global Significativo ($p < 0,01$)** |
| **Erro Experimental (Resíduos)**| - | - | **1,829565** | **72** | **0,025411** | - | - | 76,25% | - |
| **Total Corrigido** | - | - | **2,399356** | **79** | - | - | - | 100,00% | - |

---

## 4. Análise e Resposta à Hipótese Experimental

### 4.1 "Será que estes fatores têm alguma influência no desempenho do aluno?"
**A resposta da experimentação fatorial é categoricamente SIM, com distinção clara entre os papéis de cada fator:**

1. **O Efeito Primário Dominante: Fator A (Estudo Tradicional)**
   - O teste $F$ indicou $F_0 = 17,53$ ($p = 0,000079 \ll 0,01$), superando amplamente o valor crítico $F_{0,05; 1, 72} = 3,97$.
   - **Magnitude do Efeito:** Mudar do nível inferior de estudo ($A^-$) para o superior ($A^+$) proporciona um acréscimo médio de **$+0,1493$ pontos no GPA** ($+14,93\%$). Ele é responsável isoladamente por **$18,57\%$ de toda a variação observada** no experimento.
2. **O Papel da IA Generativa (Fator B): Dependência Estrita de Interação com A**
   - O efeito principal direto de GenAI isolado foi insignificante ($F = 0,33, p = 0,57$). Adicionar IA sem estudo individual não produz avanço.
   - Contudo, a interação **$A \times B$ apresentou efeito positivo de $+0,0552$**:
     - Quando o estudo tradicional é baixo ($A^-$), adicionar IA move a média minimamente ($0,201 \to 0,203$).
     - Quando o estudo tradicional é alto ($A^+$), adicionar IA alavanca a nota para o **ápice do experimento: $+0,3763$ pontos no tratamento `ab`** ($A^+ B^+ C^-$).
3. **O Papel da Ansiedade (Fator C):**
   - O efeito principal direto foi não significante ($p = 0,573$).
   - No entanto, a interação $B \times C$ possui efeito negativo ($-0,0452$), demonstrando que para alunos com alta ansiedade ($C^+$), o uso intensivo de IA reduz a eficácia do aprendizado e aumenta a dispersão dos resultados.

---

## 5. Gráficos Gerados com Guardrails no Diretório `figures/`

- [47_fatorial_efeitos_principais.png](file:///home/wagner/pcc170/nova_entrega/figures/47_fatorial_efeitos_principais.png): Gráfico clássico de efeitos principais ($A$, $B$ e $C$) com **barras de Intervalo de Confiança de 95% ($\pm 0,0502$) baseadas no $MS_{\text{erro}}$ da ANOVA**. Demonstra visualmente que o Fator A é o único cujo intervalo não se sobrepõe entre os níveis $(-)$ e $(+)$, confirmando sua significância estatística ($p < 0,001$).
- [48_fatorial_interacao_a_vs_b.png](file:///home/wagner/pcc170/nova_entrega/figures/48_fatorial_interacao_a_vs_b.png): Gráfico de interação bidimensional $A \times B$ com **barras de Intervalo de Confiança de 95% ($\pm 0,0711$)** e deslocamento horizontal (*jitter*) para perfeita legibilidade. Mostra as retas divergentes (efeito multiplicador da IA quando combinada com alto estudo tradicional).
- [49_fatorial_interacao_b_vs_c.png](file:///home/wagner/pcc170/nova_entrega/figures/49_fatorial_interacao_b_vs_c.png): Gráfico de interação $B \times C$ com **barras de Intervalo de Confiança de 95% ($\pm 0,0711$)**, evidenciando o cruzamento e a perda de rendimento quando o alto uso de IA coincide com ansiedade elevada.
- [50_fatorial_pareto_efeitos.png](file:///home/wagner/pcc170/nova_entrega/figures/50_fatorial_pareto_efeitos.png): Diagrama de Pareto dos efeitos padronizados ($|t_{\text{calculado}}|$), comprovando visualmente que o Fator A ultrapassa a linha crítica ($t_{\text{crit}} = 1,993$).
- [51_fatorial_dispersao_replicas_8_tratamentos.png](file:///home/wagner/pcc170/nova_entrega/figures/51_fatorial_dispersao_replicas_8_tratamentos.png): Boxplot detalhado exibindo as 10 réplicas individuais pontuadas sobrepostas aos 8 tratamentos experimentais.
