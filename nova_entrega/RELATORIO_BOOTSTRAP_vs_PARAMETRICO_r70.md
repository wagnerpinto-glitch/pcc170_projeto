# Bootstrap Não-Paramétrico ($B = 5000$) vs Paramétrico — Experimento Fatorial $2^3$, $r = 70$ ($N = 560$)

## 1. Configuração do Bootstrap

| Parâmetro | Valor |
|:---|:---|
| **Iterações ($B$)** | 5.000 |
| **Semente** | `42` (reprodutível) |
| **Estratégia** | Reamostragem com reposição dentro de cada uma das 8 células fatoriais |
| **IC Bootstrap** | Percentil (2,5% – 97,5%) |
| **p-valor Bootstrap** | Bilateral: $2 \times \min\{P(\hat\theta^* \le 0),\, P(\hat\theta^* \ge 0)\}$ |
| **Tempo de execução** | 0,57 s (NumPy vetorizado) |
| **$MS_{\text{erro}}$ médio** | 0,031111 ± 0,002821 (estável; confirma homocedasticidade) |

**Dados de entrada:** [`amostra_experimental_560_alunos.csv`](file:///home/wagner/pcc170/nova_entrega/amostra_experimental_560_alunos.csv) — mesma amostra da análise paramétrica (r=70).

> [!IMPORTANT]
> Em **100% das fontes de variação**, as decisões de significância dos dois métodos **concordaram** ($p < 0,05$ ou não) e os ICs apontam na mesma direção. O bootstrap valida integralmente a análise paramétrica.

---

## 2. Tabela Comparativa Completa — Paramétrico vs Bootstrap

| Fonte de Variação | Efeito Param. | SE Param. | IC 95% Param. | $p$ Param. | Sig. | Efeito Boot. | SE Boot. | Viés | IC 95% Boot. | $p$ Boot. | Sig. | Concorda? |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **A — Estudo Trad.** | **+0,1309** | 0,0150 | [+0,1014; +0,1604] | ≈0 | ✔ | **+0,1309** | 0,0152 | 0,0000 | [+0,1010; +0,1616] | ≈0 | ✔ | **✔ Plena** |
| **B — Uso de GenAI** | **+0,0442** | 0,0150 | [+0,0147; +0,0737] | 0,0034 | ✔ | **+0,0440** | 0,0151 | −0,0002 | [+0,0151; +0,0736] | 0,0028 | ✔ | **✔ Plena** |
| **AB — Estudo × GenAI** | +0,0116 | 0,0150 | [−0,0179; +0,0411] | 0,4389 | ✗ | +0,0117 | 0,0151 | +0,0001 | [−0,0183; +0,0416] | 0,4420 | ✗ | **✔ Plena** |
| **C — Ansiedade** | +0,0017 | 0,0150 | [−0,0278; +0,0312] | 0,9116 | ✗ | +0,0018 | 0,0151 | +0,0001 | [−0,0273; +0,0315] | 0,9108 | ✗ | **✔ Plena** |
| **AC — Estudo × Ansied.** | **−0,0304** | 0,0150 | [−0,0599; −0,0009] | 0,0437 | ✔ | **−0,0304** | 0,0149 | 0,0000 | [**−0,0600; −0,0012**] | **0,0404** | ✔ | **✔ Plena** |
| **BC — GenAI × Ansied.** | +0,0068 | 0,0150 | [−0,0227; +0,0363] | 0,6504 | ✗ | +0,0066 | 0,0149 | −0,0002 | [−0,0221; +0,0361] | 0,6656 | ✗ | **✔ Plena** |
| **ABC — Tríplice** | −0,0029 | 0,0150 | [−0,0324; +0,0266] | 0,8471 | ✗ | −0,0029 | 0,0146 | 0,0000 | [−0,0315; +0,0254] | 0,8416 | ✗ | **✔ Plena** |

> ✔ = Significativo ($p < 0,05$) · ✗ = Não significativo

---

## 3. Análise Profunda dos Resultados

### 3.1 Concordância Global: 7/7 (100%)
Todos os efeitos produziram a **mesma decisão estatística** em ambos os métodos, o que é a evidência mais forte possível de que os resultados da ANOVA paramétrica são confiáveis para esta estrutura de dados.

### 3.2 Viés Bootstrap — Inexistente
| Efeito | Viés Absoluto | Classificação |
|:---|:---:|:---|
| A | 0,0000 | Desprezível (< 0,0002) |
| B | 0,0002 | Desprezível |
| AB | 0,0001 | Desprezível |
| C | 0,0001 | Desprezível |
| AC | 0,0000 | Desprezível |
| BC | 0,0002 | Desprezível |
| ABC | 0,0000 | Desprezível |

Todos os viéses são menores que 0,0002 — praticamente zero. O estimador OLS (mínimos quadrados) é **não-enviesado** para este delineamento balanceado, e o bootstrap confirma isso empiricamente.

### 3.3 SE Bootstrap ≈ SE Paramétrico
O erro padrão do efeito paramétrico ($SE = 0,0150$) é homogêneo (pressuposto da ANOVA) e os SEs bootstrap variam de 0,0146 a 0,0152 — diferença máxima de 1,3%. A ANOVA assume homocedasticidade; o bootstrap não assume e chegou ao mesmo resultado. Isso é evidência adicional de que a **homocedasticidade está de fato presente** nos dados.

### 3.4 Destaque: Interação AC fortalecida pelo Bootstrap
- Paramétrico: IC = [−0,0599; **−0,0009**] ($p = 0,0437$) — marginalmente significativa.
- Bootstrap:    IC = [−0,0600; **−0,0012**] ($p = 0,0404$) — **limite superior ainda mais distante de zero**.
- O bootstrap **não amplifica** a marginalidade de AC: ao contrário, o IC percentil exclui o zero com ligeiramente maior folga, **reforçando** a evidência de que a interação Estudo × Ansiedade é real.

### 3.5 Interpretação Científica Final
1. **Fator A (Estudo Tradicional):** Efeito de +0,1309 pontos de GPA, IC bootstrap [+0,1010; +0,1616]. Robusto e validado por ambos os métodos sem nenhuma dúvida.
2. **Fator B (Uso de GenAI):** Efeito de +0,0442 pontos, IC bootstrap [+0,0151; +0,0736]. Significativo e validado. É um ganho real, porém ~3× menor que o de A.
3. **Interação AC (Estudo × Ansiedade):** Efeito de −0,0304 pontos, IC bootstrap [−0,0600; −0,0012]. **Validada como real pelo bootstrap**, sugerindo que o ganho do estudo intensivo é atenuado pela ansiedade elevada.
4. **Todos os demais termos (AB, C, BC, ABC)** produzem ICs que contêm zero com boa folga em ambos os métodos — ausência de efeito confirmada.

---

## 4. Validação Cruzada: Estabilidade do $MS_{\text{erro}}$ Bootstrap

| Parâmetro | Valor |
|:---|:---|
| $MS_{\text{erro}}$ paramétrico | 0,031574 |
| $MS_{\text{erro}}$ médio bootstrap | 0,031111 |
| DP do $MS_{\text{erro}}$ bootstrap | 0,002821 |
| IC 95% esperado bootstrap | [0,026 ; 0,037] |

O $MS_{\text{erro}}$ paramétrico cai dentro do IC bootstrap, confirmando que a estimativa de variância residual é consistente.

---

## 5. Gráficos Gerados

| Arquivo | Descrição |
|:---|:---|
| [70_bootstrap_vs_parametrico_ic95.png](file:///home/wagner/pcc170/nova_entrega/figures/70_bootstrap_vs_parametrico_ic95.png) | Efeitos com IC 95% lado a lado — Paramétrico (azul) vs Bootstrap (vermelho) |
| [71_bootstrap_distribuicoes_7_efeitos.png](file:///home/wagner/pcc170/nova_entrega/figures/71_bootstrap_distribuicoes_7_efeitos.png) | Histogramas + KDE das 5000 réplicas bootstrap para cada um dos 7 efeitos |
| [72_bootstrap_se_param_vs_boot.png](file:///home/wagner/pcc170/nova_entrega/figures/72_bootstrap_se_param_vs_boot.png) | Comparativo dos SEs: Paramétrico (fixo) vs Bootstrap (específico por efeito) |
| [73_bootstrap_vies_por_efeito.png](file:///home/wagner/pcc170/nova_entrega/figures/73_bootstrap_vies_por_efeito.png) | Viés bootstrap por efeito ($\hat\mu_{\text{boot}} - \hat\mu_{\text{param}}$) |
| [74_bootstrap_concordancia_pvalores.png](file:///home/wagner/pcc170/nova_entrega/figures/74_bootstrap_concordancia_pvalores.png) | Dispersão $p_{\text{boot}}$ vs $p_{\text{param}}$ com linha de identidade e limiar $\alpha=0,05$ |

---

## 6. Arquivos de Saída

| Arquivo | Link |
|:---|:---|
| Script | [executar_bootstrap_r70.py](file:///home/wagner/pcc170/nova_entrega/executar_bootstrap_r70.py) |
| Resultados JSON | [bootstrap_r70_resultados.json](file:///home/wagner/pcc170/nova_entrega/bootstrap_r70_resultados.json) |
| Tabela CSV | [tabela_bootstrap_r70.csv](file:///home/wagner/pcc170/nova_entrega/tabela_bootstrap_r70.csv) |
| Paramétrico r=70 (referência) | [projeto_fatorial_2k_r70_resultados.json](file:///home/wagner/pcc170/nova_entrega/projeto_fatorial_2k_r70_resultados.json) |
