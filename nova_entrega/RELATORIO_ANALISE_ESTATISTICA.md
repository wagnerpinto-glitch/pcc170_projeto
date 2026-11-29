# Relatório de Análise Exploratória e Estatística

## 1. Visão Geral do Dataset

- **Fonte de dados:** `csv/ai_student_impact_dataset.csv`
- **Volume de observações:** 50.000 estudantes
- **Número de variáveis:** 16 colunas originais (+ métricas derivadas no pipeline analítico: `GPA_Delta`, `Total_Study_Time`, `GenAI_Ratio`, `AI_Usage_Tier`)
- **Qualidade dos dados:**
  - Valores nulos/ausentes: **0** em todas as variáveis (100% de completude).
  - Registros duplicados: **0** duplicatas.
  - Tipos de dados íntegros: numéricas contínuas (horas, scores), ordinais (ano letivo, burnout, prompt skill) e categóricas nominais (área do curso, caso de uso, política institucional).

---

## 2. Dicionário de Variáveis e Resumo Paramétrico / Não-Paramétrico

| Variável | Tipo | Média ± DP | Mediana [IQR] | Mín - Máx | Assimetria (Skew) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `Student_ID` | Identificador | - | - | 100001 - 150000 | - |
| `Pre_Semester_GPA` | Contínua | 3.15 ± 0.48 | 3.21 [0.69] | 1.18 - 4.00 | -0.60 |
| `Post_Semester_GPA` | Contínua | 3.35 ± 0.50 | 3.42 [0.73] | 1.00 - 4.00 | -0.68 |
| `GPA_Delta` *(Post - Pre)* | Contínua | +0.20 ± 0.19 | +0.20 [0.24] | -0.92 a +1.01 | -0.22 |
| `Weekly_GenAI_Hours` | Contínua | 8.43 ± 8.27 h | 5.80 [9.33] h | 0.00 - 40.00 h | +1.61 (cauda longa à direita) |
| `Traditional_Study_Hours`| Contínua | 11.21 ± 5.16 h | 11.18 [7.15] h | 1.00 - 35.86 h | +0.13 (quase normal) |
| `Perceived_AI_Dependency`| Ordinal (1-10)| 3.51 ± 2.27 | 3.00 [3.00] | 1 - 10 | +0.94 |
| `Anxiety_Level_During_Exams`| Ordinal (1-10)| 4.27 ± 2.14 | 4.00 [3.00] | 1 - 10 | +0.36 |
| `Skill_Retention_Score` | Contínua (0-100)| 75.80 ± 13.28 | 76.00 [18.37] | 10.78 - 100.00 | -0.22 |
| `Tool_Diversity` | Discreta (1-5) | 2.65 ± 1.25 | 2.00 [2.00] | 1 - 5 | +0.32 |

### Distribuições Categóricas Principais:
- **Major_Category:** STEM (29.98%), Business (20.08%), Humanities (19.98%), Arts (15.02%), Medical (14.94%).
- **Prompt_Engineering_Skill:** Beginner (36.99%), Intermediate (35.39%), Advanced (27.62%).
- **Primary_Use_Case:** Debugging/Troubleshooting (24.59%), Copywriting/Drafting (24.02%), Ideation (21.44%), Summarizing/Reading (17.27%), Direct Answer Generation (12.68%).
- **Institutional_Policy:** Allowed with Citation (50.45%), Actively Encouraged (29.98%), Strict Ban (19.58%).
- **Paid_Subscription:** Não (57.69%), Sim (42.31%).
- **Burnout_Risk_Level:** Médio (42.29%), Baixo (32.74%), Alto (24.97%).

---

## 3. Testes Estatísticos de Hipóteses Conduzidos

1. **Evolução de Notas Pré vs Pós-Semestre:**
   - *Teste t pareado:* $t = 242.73$, $p < 0.0001$.
   - *Teste de Wilcoxon (não paramétrico):* $W = 75.936.872$, $p < 0.0001$.
   - *Interpretação:* Houve um ganho médio significativo de $+0.203$ pontos no GPA no pós-semestre em toda a base amostral.

2. **Diferença de Ganho Acadêmico (`GPA_Delta`) por Área (`Major_Category`):**
   - *ANOVA One-Way:* $F = 32.27$, $p = 6.67 \times 10^{-27}$.
   - *Kruskal-Wallis:* $H = 136.62$, $p = 1.49 \times 10^{-28}$.
   - *Interpretação:* Estudantes da área STEM obtiveram o maior ganho de GPA ($+0.217$) e maior uso semanal de IA ($10.49\text{ h}$), seguidos pela área Médica ($+0.201$).

3. **Associação entre Dependência de IA e Risco de Burnout:**
   - *Kruskal-Wallis:* $H = 6201.90$, $p < 0.0001$.
   - *Horas Semanais de GenAI vs Burnout:* $H = 9975.54$, $p < 0.0001$.
   - *Interpretação:* O grupo com risco Alto de Burnout gasta em média $15.21\text{ h/sem}$ com IA e possui dependência média de $5.70$, contra $4.64\text{ h/sem}$ e dependência de $2.31$ no grupo de Baixo Risco.

4. **Efeito da Política Institucional sobre o Nível de Burnout:**
   - *Qui-Quadrado ($\chi^2$):* $\chi^2 = 153.40$, $p = 3.81 \times 10^{-32}$.
   - *Interpretação:* Ambientes com proibição estrita (*Strict Ban*) apresentaram a maior taxa de estudantes em Alto Risco de Burnout (**29.76%**), em comparação com políticas de uso permitido com citação (**23.83%**) ou ativamente incentivadas (**23.77%**).

---

## 4. Principais Insights e Descobertas Estratégicas

### 4.1 O "Efeito Não-Linear" do Uso da IA (Curva U Invertida)
Ao estratificar o uso de IA em quartis:
- **Q1 (Baixo, até 2.1 h):** $\Delta\text{GPA} = +0.188$, Retenção: $75.65$, Ansiedade: $3.81$, Estudo Tradicional: $11.89\text{ h}$.
- **Q2 (Médio-Baixo, 2.1 a 5.8 h):** $\Delta\text{GPA} = +0.206$, Retenção: $76.43$, Ansiedade: $3.90$, Estudo Tradicional: $11.68\text{ h}$.
- **Q3 (Médio-Alto, 5.8 a 11.4 h):** $\Delta\text{GPA} = +0.229$, Retenção: $77.12$, Ansiedade: $4.21$, Estudo Tradicional: $11.21\text{ h}$. **(Ponto Ótimo)**
- **Q4 (Intensivo, > 11.4 h):** $\Delta\text{GPA} = +0.190$, Retenção: $73.99$, Ansiedade: $5.16$, Estudo Tradicional: $10.05\text{ h}$.

> **Achado Crítico:** O benefício acadêmico atinge o pico na faixa intermediária (Q3). No quartil intensivo (Q4), o ganho no GPA regride, a retenção de habilidades cai para o menor patamar e os níveis de ansiedade e dependência disparam.

### 4.2 Domínio de Prompt Engineering como Alavanca de Aprendizagem
- Estudantes com nível **Avançado** em Prompt Engineering alcançaram uma melhora média no GPA de $+0.248$, enquanto os níveis **Iniciante** e **Intermediário** ficaram em $+0.185$ e $+0.187$.
- O conhecimento de prompt permite ao aluno usar a ferramenta de forma socrática e metodológica em vez de cópia superficial.

### 4.3 O Perigo da "Geração Direta de Respostas" vs "Depuração"
- **Debugging / Troubleshooting:** Maior score de retenção de habilidades ($78.07$). A ferramenta atua como tutora técnica.
- **Direct Answer Generation:** Menor score de retenção de conhecimento ($73.72$). O atalho cognitivo compromete o aprendizado a longo prazo.

### 4.4 O Paradoxo do Estudo Tradicional
- Houve correlação positiva moderada ($r = 0.138$) entre `Traditional_Study_Hours` e `Post_Semester_GPA`.
- A IA generativa não substitui a necessidade do estudo tradicional; os alunos que combinam estudo independente com uso focado de IA apresentam as melhores notas e maior retenção.

---

## 5. Gráficos Gerados e Guardrails Visuais

Todos os gráficos foram gerados seguindo rigorosamente os guardrails estabelecidos:
1. **Geração Individual:** Cada visualização foi produzida e salva em seu próprio arquivo isolado (sem subplots ou figuras compostas).
2. **Legendas Externas:** Todas as legendas foram posicionadas fora da área gráfica útil (`bbox_to_anchor=(1.03, 1)` com `loc='upper left'`), garantindo máxima legibilidade sem obstrução dos dados.

As figuras estão salvas em alta resolução (300 DPI) no diretório `figures/`:
1. `01_matriz_correlacao.png`: Mapa térmico completo com Pearson.
2. `02_densidade_pre_vs_post_gpa.png`: Comparação de densidade (KDE) de GPA Pré vs Pós-Semestre com legenda externa.
3. `03_distribuicao_delta_gpa.png`: Histograma e curva de densidade do ganho acadêmico ($\Delta\text{GPA}$) com marcações de referência externas.
4. `04_genai_horas_por_dependencia.png`: Carga horária semanal de GenAI por nível de dependência percebida (1 a 10).
5. `05_genai_horas_por_burnout.png`: Boxplot de horas semanais estratificado por nível de risco de Burnout.
6. `06_retencao_por_caso_de_uso.png`: Boxplot ordenado de retenção de habilidades por caso de uso com paleta e legenda externa.
7. `07_delta_gpa_prompt_skill.png`: Violino de variação do GPA pelo nível de Prompt Engineering.
8. `08_burnout_por_politica.png`: Composição percentual empilhada de risco de Burnout por política institucional.
9. `09_dependencia_media_por_politica.png`: Nível médio de dependência de IA por tipo de política institucional.
10. `10_retencao_por_quartil_uso_ia.png`: Impacto das faixas de intensidade de uso de IA na retenção cognitiva a longo prazo.
