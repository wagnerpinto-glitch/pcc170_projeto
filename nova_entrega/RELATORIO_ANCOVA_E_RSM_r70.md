# Reavaliação Experimental via ANCOVA e Superfície de Resposta (RSM) — $r = 70$ ($N = 560$)

Este documento apresenta a reavaliação dos resultados da amostra $r = 70$ ($N = 560$) aplicando as duas extensões metodológicas para redução do Erro Experimental ($SSE$) e captura de não-linearidades: **ANCOVA** (controle de covariáveis) e **Regressão Contínua / Superfície de Resposta Quadrática (RSM de 2ª Ordem)**.

---

## 1. Comparação Global dos Modelos ($N = 560$)

Dados completos em [tabela_comparacao_modelos_ancova_rsm_r70.csv](file:///home/wagner/pcc170/nova_entrega/tabela_comparacao_modelos_ancova_rsm_r70.csv).

| Modelo | GL (Mod / Erro) | $R^2$ (%) | $R^2_{\text{aj}}$ (%) | $SSE$ (%) | $MS_{\text{erro}}$ | AIC | $F$ Global ($p$-valor) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1. Fatorial $2^3$ (Baseline)** | 7 / 552 | 13,97% | 12,88% | 86,03% | 0,031574 | $-337,89$ | $12,80$ ($2,75 \times 10^{-15}$) |
| **2. ANCOVA-1 (+ `Pre_GPA`)** | 8 / 551 | 15,47% | 14,24% | 84,53% | 0,031081 | $-345,72$ | $12,60$ ($1,10 \times 10^{-16}$) |
| **3. ANCOVA-2 (+ 4 Covariáveis)** | 11 / 548 | **23,77%** | **22,24%** | **76,23%** | **0,028179** | **$-397,66$** | **$15,54$ ($1,52 \times 10^{-26}$)** |
| **4. Contínuo Linear + Interações** | 7 / 552 | 18,00% | 16,96% | 82,00% | 0,030093 | $-364,78$ | $17,31$ ($8,96 \times 10^{-21}$) |
| **5. RSM Quadrática (2ª Ordem)** | 9 / 550 | **19,50%** | **18,18%** | **80,50%** | **0,029651** | **$-371,10$** | **$14,80$ ($1,31 \times 10^{-21}$)** |

- **Ganho com ANCOVA-2:** $R^2$ saltou de **$13,97\% \to 23,77\%$** ($+9,80$ p.p.), reduzindo o $SSE$ de **$86,03\% \to 76,23\%$** e o $MS_{\text{erro}}$ em **$10,8\%$** ($0,031574 \to 0,028179$).
- **Ganho com RSM Quadrática:** Sem adicionar nenhuma covariável externa (apenas removendo a dicotomização e incluindo termos quadráticos), $R^2$ subiu de **$13,97\% \to 19,50\%$** ($+5,53$ p.p.) e o AIC melhorou em $33,2$ pontos.

---

## 2. Reavaliação dos Efeitos Fatoriais na ANCOVA

Dados em [tabela_efeitos_fatorial_vs_ancova_r70.csv](file:///home/wagner/pcc170/nova_entrega/tabela_efeitos_fatorial_vs_ancova_r70.csv).

| Fonte de Variação | Baseline $2^3$ ($p$) | ANCOVA-1 (`+Pre_GPA`) ($p$) | ANCOVA-2 (`+4 Cov.`) ($p$) | Impacto do Controle |
| :--- | :---: | :---: | :---: | :--- |
| **A (Estudo Tradicional)** | $+0,1309$ ($0,0000$) | $+0,1283$ ($0,0000$) | **$+0,1097$ ($0,0000$)** | Permanece dominante e altamente significativo |
| **B (Uso de GenAI)** | $+0,0442$ ($0,0034$) | $+0,0418$ ($0,0052$) | **$+0,0606$ ($0,0002$)** | **Fortalecido** ao controlar dependência e retenção |
| **AC (Estudo × Ansiedade)** | $-0,0304$ ($0,0437$) | $-0,0308$ ($0,0390$) | **$-0,0327$ ($0,0215$)** | **Confirmado e fortalecido** ($p: 0,044 \to 0,022$) |
| **AB (Estudo × GenAI)** | $+0,0116$ ($0,4389$) | $+0,0107$ ($0,4751$) | $+0,0056$ ($0,6926$) | Não significativo no modelo binário |
| **C (Ansiedade)** | $+0,0017$ ($0,9116$) | $+0,0004$ ($0,9790$) | $+0,0181$ ($0,2224$) | Não significativo |
| **BC (GenAI × Ansiedade)** | $+0,0068$ ($0,6504$) | $+0,0078$ ($0,6018$) | $+0,0186$ ($0,1982$) | Não significativo |
| **ABC (Interação Tríplice)** | $-0,0029$ ($0,8471$) | $-0,0025$ ($0,8664$) | $-0,0033$ ($0,8169$) | Não significativo |

---

## 3. Descobertas da Superfície de Resposta Quadrática (RSM de 2ª Ordem)

Variáveis contínuas centradas nas médias amostrais (`Estudo = 11,48h`, `GenAI = 10,08h`, `Ansiedade = 4,60`). Dados em [tabela_rsm_quadratica_r70.csv](file:///home/wagner/pcc170/nova_entrega/tabela_rsm_quadratica_r70.csv).

| Termo RSM | Coeficiente ($\beta$) | $t$ | $p$-valor | Significância ($\alpha = 0,05$) | Interpretação |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `Intercept` | $+0,261262$ | $+20,277$ | $< 0,0001$ | Sim | $\Delta\text{GPA}$ médio no ponto central |
| `xA` (Estudo) | $+0,015179$ | $+10,382$ | $< 0,0001$ | **Sim** | $+0,0152$ de $\Delta\text{GPA}$ por hora adicional/sem |
| `xB` (GenAI) | $+0,004034$ | $+3,457$ | $0,0006$ | **Sim** | $+0,0040$ de $\Delta\text{GPA}$ por hora adicional/sem |
| `I(xB ** 2)` (GenAI²) | **$-0,000209$** | **$-3,035$** | **$0,0025$** | **Sim** | **Retornos decrescentes (saturação) no uso de GenAI** |
| `xA:xB` (Estudo × GenAI) | **$+0,000485$** | **$+2,743$** | **$0,0063$** | **Sim** | **Sinergia positiva contínua entre Estudo e GenAI** |
| `xC` (Ansiedade) | $+0,001698$ | $+0,445$ | $0,6566$ | Não | Sem efeito linear isolado |
| `I(xA ** 2)` (Estudo²) | $+0,000150$ | $+0,663$ | $0,5079$ | Não | Efeito do estudo é essencialmente linear |
| `I(xC ** 2)` (Ansiedade²) | $-0,001763$ | $-1,225$ | $0,2212$ | Não | Sem curvatura significativa |
| `xA:xC` (Estudo × Ansiedade) | $-0,001076$ | $-1,530$ | $0,1265$ | Não | Tendência negativa |
| `xB:xC` (GenAI × Ansiedade) | $+0,000305$ | $+0,828$ | $0,4080$ | Não | Não significativo |

- **Ponto Ótimo no Domínio Observado (`P5–P95`):**
  - `Traditional_Study_Hours = 19,52 h/sem`, `Weekly_GenAI_Hours = 29,42 h/sem`, `Anxiety_Level_During_Exams = 3,51` $\rightarrow$ **$\Delta\text{GPA}$ previsto $= +0,4803$**.

---

## 4. Conclusões da Reavaliação

1. **Consistência absoluta dos achados principais:** Controlar covariáveis na **ANCOVA** não anulou nenhum dos achados do Fatorial $2^3$; pelo contrário, reduziu o erro em ~10 p.p. e **fortaleceu** a significância tanto de **B (GenAI)** ($p = 0,0034 \to 0,0002$) quanto de **AC (Estudo × Ansiedade)** ($p = 0,0437 \to 0,0215$).
2. **O que a RSM revelou além do Fatorial $2^3$:** Ao trabalhar na escala contínua de 2ª ordem, a RSM revelou dois fenômenos reais ocultos pela dicotomização binária:
   - **Curvatura negativa em GenAI (`xB²`, $p = 0,0025$):** o uso moderado de GenAI traz ganhos, mas há **saturação / retornos decrescentes** em horas muito altas.
   - **Sinergia contínua `Estudo × GenAI` ($p = 0,0063$):** o uso de GenAI potencializa mais o desempenho quando acompanhado de muitas horas de estudo tradicional.

---

## 5. Arquivos e Gráficos Gerados (`nova_entrega/`)

- **Script:** [executar_ancova_e_rsm_r70.py](file:///home/wagner/pcc170/nova_entrega/executar_ancova_e_rsm_r70.py)
- **JSON e CSVs:** [ancova_e_rsm_r70_resultados.json](file:///home/wagner/pcc170/nova_entrega/ancova_e_rsm_r70_resultados.json) · [tabela_comparacao_modelos_ancova_rsm_r70.csv](file:///home/wagner/pcc170/nova_entrega/tabela_comparacao_modelos_ancova_rsm_r70.csv) · [tabela_efeitos_fatorial_vs_ancova_r70.csv](file:///home/wagner/pcc170/nova_entrega/tabela_efeitos_fatorial_vs_ancova_r70.csv) · [tabela_rsm_quadratica_r70.csv](file:///home/wagner/pcc170/nova_entrega/tabela_rsm_quadratica_r70.csv)
- **Gráficos:**
  - [81_comparativo_r2_mse_fatorial_ancova_rsm.png](file:///home/wagner/pcc170/nova_entrega/figures/81_comparativo_r2_mse_fatorial_ancova_rsm.png)
  - [82_ancova_efeitos_ajustados_vs_fatorial.png](file:///home/wagner/pcc170/nova_entrega/figures/82_ancova_efeitos_ajustados_vs_fatorial.png)
  - [83_rsm_superficie_contorno_estudo_vs_genai.png](file:///home/wagner/pcc170/nova_entrega/figures/83_rsm_superficie_contorno_estudo_vs_genai.png)
  - [84_rsm_curva_marginal_estudo.png](file:///home/wagner/pcc170/nova_entrega/figures/84_rsm_curva_marginal_estudo.png)
