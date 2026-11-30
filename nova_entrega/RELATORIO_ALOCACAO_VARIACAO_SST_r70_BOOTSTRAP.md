# Alocação da Variação ($SST$) e Erro Experimental ($SSE$) — $r = 70$ ($N = 560$) com Bootstrap ($B = 5000$)

Este documento apresenta a decomposição integral da **Soma de Quadrados Total ($SST$)** em seus componentes fatoriais e no **Erro Experimental ($SSE$)** para o projeto fatorial $2^3$ com $r = 70$ réplicas ($N = 560$), validada por reamostragem **Bootstrap ($B = 5000$)**.

---

## 1. Tabela de Alocação da Variação ($SST = SS_{\text{Modelo}} + SSE$)

Dados completos em [tabela_alocacao_variacao_r70_bootstrap.csv](file:///home/wagner/pcc170/nova_entrega/tabela_alocacao_variacao_r70_bootstrap.csv) e [alocacao_variacao_r70_bootstrap.json](file:///home/wagner/pcc170/nova_entrega/alocacao_variacao_r70_bootstrap.json).

| Fonte de Variação | GL | $SS$ Paramétrico | $MS$ Paramétrico | Alocação % ($SS/SST$) | Bootstrap % Média | Bootstrap IC 95% (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **A (Estudo Tradicional)** | 1 | **2,400052** | 2,400052 | **11,85%** | **12,00%** | $[7,47\%;\, 17,11\%]$ |
| **B (Uso de GenAI)** | 1 | **0,273996** | 0,273996 | **1,35%** | **1,53%** | $[0,15\%;\, 3,92\%]$ |
| **AC (Estudo × Ansiedade)** | 1 | **0,128988** | 0,128988 | **0,64%** | **0,79%** | $[0,01\%;\, 2,46\%]$ |
| **AB (Estudo × GenAI)** | 1 | 0,018943 | 0,018943 | 0,09% | 0,25% | $[0,00\%;\, 1,15\%]$ |
| **BC (GenAI × Ansiedade)** | 1 | 0,006494 | 0,006494 | 0,03% | 0,18% | $[0,00\%;\, 0,89\%]$ |
| **ABC (Interação Tríplice)** | 1 | 0,001175 | 0,001175 | 0,01% | 0,15% | $[0,00\%;\, 0,78\%]$ |
| **C (Ansiedade)** | 1 | 0,000389 | 0,000389 | 0,00% | 0,16% | $[0,00\%;\, 0,84\%]$ |
| **Modelo Global (Tratamentos)** | **7** | **2,830036** | **0,404291** | **13,97%** | **15,06%** | **$[10,12\%;\, 20,50\%]$** |
| **Erro Experimental ($SSE$ / Resíduos)** | **552** | **17,428622** | **0,031574** | **86,03%** | **84,94%** | **$[79,50\%;\, 89,88\%]$** |
| **Total Corrigido ($SST$)** | **559** | **20,258658** | — | **100,00%** | **100,00%** | — |

---

## 2. Interpretação Experimental (Paramétrico vs. Bootstrap)

1. **Predomínio do Erro Experimental ($SSE = 86,03\%$):**
   - Dos $20,2587$ de variação total ($SST$), **$17,4286$ ($86,03\%$)** pertencem ao erro experimental ($MS_{\text{erro}} = 0,031574$, $\hat{\sigma} \approx 0,1777$).
   - No Bootstrap ($B = 5000$), a parcela do erro experimental oscila entre **$79,50\%$ e $89,88\%$** (média $84,94\%$). Isso confirma que a maior parte da variabilidade no $\Delta\text{GPA}$ decorre de características individuais dos alunos não capturadas pelos três fatores binários.
2. **Alocação dentro da Variância Explicada ($SS_{\text{Modelo}} = 13,97\%$):**
   - **Fator A (Estudo Tradicional):** responde por **$11,85\%$ de $SST$** (Bootstrap: $12,00\%$, IC 95% $[7,47\%;\, 17,11\%]$), o que equivale a **$84,8\%$ de toda a variância explicada pelo modelo**.
   - **Fator B (Uso de GenAI):** responde por **$1,35\%$ de $SST$** (Bootstrap: $1,53\%$, IC 95% $[0,15\%;\, 3,92\%]$) — embora pequeno, o intervalo Bootstrap exclui zero com segurança.
   - **Interação A×C (Estudo × Ansiedade):** responde por **$0,64\%$ de $SST$** (Bootstrap: $0,79\%$, IC 95% $[0,01\%;\, 2,46\%]$), também com limite inferior acima de zero.
   - **Termos nulos ($AB, C, BC, ABC$):** somam juntos apenas **$0,13\%$ de $SST$** e todos apresentam limite inferior igual a $0,00\%$ no Bootstrap.
3. **Nota metodológica sobre o leve viés positivo de $SS$ no Bootstrap:**
   - Como a Soma de Quadrados é uma estatística quadrática ($SS \propto \hat{\text{efeito}}^2$), a variabilidade da reamostragem introduz um pequeno viés positivo esperado na média Bootstrap de $SS_{\text{Modelo}}$ ($15,06\%$ vs. $13,97\%$ observado), particularmente visível nos termos próximos de zero.

---

## 3. Arquivos e Gráficos Gerados (`nova_entrega/`)

- **Script:** [executar_alocacao_variacao_r70_bootstrap.py](file:///home/wagner/pcc170/nova_entrega/executar_alocacao_variacao_r70_bootstrap.py)
- **Dados:** [tabela_alocacao_variacao_r70_bootstrap.csv](file:///home/wagner/pcc170/nova_entrega/tabela_alocacao_variacao_r70_bootstrap.csv) · [alocacao_variacao_r70_bootstrap.json](file:///home/wagner/pcc170/nova_entrega/alocacao_variacao_r70_bootstrap.json)
- **Gráficos:**
  - [79_alocacao_variacao_sst_r70_barras.png](file:///home/wagner/pcc170/nova_entrega/figures/79_alocacao_variacao_sst_r70_barras.png)
  - [80_alocacao_variacao_bootstrap_sse_vs_modelo.png](file:///home/wagner/pcc170/nova_entrega/figures/80_alocacao_variacao_bootstrap_sse_vs_modelo.png)
