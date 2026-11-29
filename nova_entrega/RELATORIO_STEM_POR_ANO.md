# Relatório Analítico: Cruzamento da Área STEM por Ano de Estudo

Este relatório aprofunda o comportamento acadêmico, o ganho de notas ($\Delta\text{GPA}$), os hábitos de estudo, retenção de conhecimento e saúde mental dos **15.059 estudantes da área STEM** (Ciência, Tecnologia, Engenharia e Matemática), estratificados por ano de estudo (`Year_of_Study`).

---

## 1. Tabela Estatística de Delta GPA em STEM por Ano

| Ano Letivo (`Year_of_Study`) | Alunos ($N$) | Média | Desvio Padrão | Moda | Mínimo | Q1 (25%) | Mediana (Q2) | Q3 (75%) | IQR | Máximo | Assimetria |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Freshman (1º Ano)** | 3.280 | **0,1490** | 0,1990 | 0,0410 | -0,7520 | 0,0300 | 0,1510 | 0,2770 | 0,2470 | 0,9850 | -0,3238 |
| **Sophomore (2º Ano)** | 2.959 | **0,1890** | 0,1973 | 0,1050 | -0,6970 | 0,0700 | 0,1860 | 0,3140 | 0,2440 | 0,8060 | -0,2261 |
| **Junior (3º Ano)** | 3.279 | **0,2404** | 0,1932 | 0,1470 | -0,8530 | 0,1230 | 0,2400 | 0,3650 | 0,2420 | 0,8850 | -0,2496 |
| **Senior (4º Ano)** | 3.273 | **0,2552** | 0,1972 | 0,1150 | -0,8240 | 0,1320 | 0,2550 | 0,3780 | 0,2460 | 0,9200 | -0,2801 |
| **Graduate (Pós-Graduação)**| 2.268 | **0,2651** | 0,1942 | 0,1610 | -0,7110 | **0,1467** | **0,2650** | **0,3930** | 0,2462 | 0,8500 | -0,3428 |

---

## 2. Métricas Multivariadas em STEM por Ano (Médias)

| Ano Letivo | Delta GPA | Horas GenAI / Sem | Estudo Tradicional / Sem | Dependência de IA (1-10) | Retenção Cognitiva (0-100) | Ansiedade em Provas (1-10) | Pré GPA | Pós GPA |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Freshman** | 0,149 | 10,59 h | 11,02 h | 3,84 | 75,76 | 4,44 | 3,151 | 3,300 |
| **Sophomore** | 0,189 | 10,59 h | 10,88 h | 3,82 | 75,94 | 4,53 | 3,153 | 3,342 |
| **Junior** | 0,240 | 10,42 h | 11,04 h | 3,76 | 75,85 | 4,42 | 3,142 | 3,383 |
| **Senior** | 0,255 | 10,63 h | 11,04 h | 3,83 | **78,53** | 4,42 | 3,147 | **3,402** |
| **Graduate** | **0,265** | 10,12 h | 11,05 h | 3,69 | **78,30** | 4,32 | 3,134 | **3,399** |

---

## 3. Testes de Hipótese para STEM

1. **Variação de Delta GPA ao Longo dos Anos:**
   - **ANOVA One-Way:** $F = 190.25$, $p = 2.24 \times 10^{-159}$ (altamente significativo).
   - **Kruskal-Wallis:** $H = 747.20$, $p = 2.10 \times 10^{-160}$.
   - *Conclusão:* A evolução do ganho de notas em STEM ao longo da formação não é aleatória; há um crescimento robusto e progressivo da eficácia de uso conforme o estudante avança.

2. **Relação entre Ano de Estudo e Risco de Burnout:**
   - **Teste Qui-Quadrado ($\chi^2$):** $\chi^2 = 246.33$, $p < 0.0001$.
   - A proporção de alunos STEM com **Alto Risco de Burnout** sobe drasticamente de **22,90%** no 1º ano para **40,26%** na pós-graduação.

---

## 4. Principais Insights da Área STEM

### 4.1 Predomínio de Debugging e Resolução de Problemas
- Mais da metade (**51,75%**) de todos os estudantes de STEM utilizam GenAI primariamente para **Debugging/Troubleshooting** (depuração de código e resolução de problemas analíticos).
- Essa categoria foi a que demonstrou a maior taxa de retenção de conhecimento no estudo geral ($78,07$), explicando por que STEM obtém os maiores ganhos acadêmicos consolidados.

### 4.2 Carga de IA Estável, mas Eficiência Crescente
- A média de horas semanais com IA generativa permanece quase constante entre calouros e formandos (em torno de $10,1\text{ h}$ a $10,6\text{ h/semana}$).
- No entanto, o retorno obtido sobre essa mesma quantidade de horas quase dobra: de $+0,149$ no 1º ano para $+0,265$ na pós-graduação. O estudante experiente gasta o mesmo tempo com IA, mas a instrui de modo mais produtivo.

### 4.3 O Alerta do Burnout na Pós-Graduação (Graduate)
- Enquanto no 1º ano apenas $22,90\%$ dos estudantes de STEM apresentam alto risco de Burnout, entre os alunos de pós-graduação esse número atinge **40,26%** (4 em cada 10 alunos).
- A pressão por pesquisa, conjugada com a alta complexidade computacional e uso intensivo de telas, gera uma sobrecarga que exige atenção institucional preventiva.

---

## 5. Gráficos Gerados com Guardrails (Individuais e Legendas Externas)

Salvos no diretório [figures/](file:///home/wagner/pcc170/nova_entrega/figures/):
- `16_stem_delta_gpa_boxplot_ano.png`: Boxplot de dispersão e quartis de $\Delta\text{GPA}$ em STEM por ano.
- `17_stem_media_mediana_moda_por_ano.png`: Comparação de Média, Mediana e Moda de notas por ano.
- `18_stem_densidade_delta_gpa_por_ano.png`: Curvas KDE sobrepostas de ganho de desempenho.
- `19_stem_burnout_por_ano.png`: Composição percentual empilhada da severidade de Burnout ao longo da carreira.
- `20_stem_horas_ia_vs_retencao_por_ano.png`: Gráfico de duplo eixo correlacionando uso de IA e retenção de habilidades.
