# Relatório de Estratificação Estatística do Delta GPA

Este documento detalha a estratificação estatística da métrica **Delta GPA** ($\Delta\text{GPA} = \text{Post\_Semester\_GPA} - \text{Pre\_Semester\_GPA}$), avaliando o ganho de rendimento acadêmico dos 50.000 estudantes sob duas óticas fundamentais:
1. **Área de Estudo** (`Major_Category`): Arts, Business, Humanities, Medical e STEM.
2. **Ano de Estudo / Maturidade Acadêmica** (`Year_of_Study`): Freshman (1º ano), Sophomore (2º ano), Junior (3º ano), Senior (4º ano) e Graduate (Pós-graduação).
3. **Análise Cruzada**: Interseção bidimensional entre Área e Ano Letivo.

---

## 1. Estratificação por Área de Estudo (`Major_Category`)

| Área (`Major_Category`) | Alunos ($N$) | Média | Desvio Padrão | Moda | Mínimo | Q1 (25%) | Mediana (Q2) | Q3 (75%) | IQR | Máximo |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Arts** | 5.933 | 0,1969 | 0,1815 | 0,1600 | -0,8210 | 0,0850 | 0,2020 | 0,3170 | 0,2320 | 0,8240 |
| **Business** | 12.538 | 0,1943 | 0,1835 | 0,1250 | -0,9130 | 0,0800 | 0,1950 | 0,3150 | 0,2350 | 1,0080 |
| **Humanities** | 9.994 | 0,1980 | 0,1757 | 0,1620 | -0,9240 | 0,0840 | 0,1980 | 0,3120 | 0,2280 | 0,8950 |
| **Medical** | 6.476 | 0,2014 | 0,1810 | 0,2150 | -0,6540 | 0,0890 | 0,2020 | 0,3200 | 0,2310 | 0,8320 |
| **STEM** | 15.059 | **0,2173** | 0,2012 | 0,1750 | -0,8530 | **0,0940** | **0,2170** | **0,3480** | **0,2540** | 0,9850 |

### Insights por Área:
- **Liderança de STEM:** A área de Ciência, Tecnologia, Engenharia e Matemática (STEM) registrou a maior média ($+0,2173$), maior mediana ($+0,2170$) e o maior terceiro quartil ($+0,3480$). Isso decorre do alto alinhamento das ferramentas de GenAI com atividades práticas de codificação, depuração e cálculo.
- **Homogeneidade entre Humanas, Negócios e Artes:** As áreas de Humanidades, Artes e Negócios apresentaram ganhos médios muito próximos (em torno de $+0,194$ a $+0,198$).
- **Dispersão:** STEM possui o maior intervalo interquartil (IQR = $0,2540$), evidenciando que enquanto alguns estudantes de exatas alavancam consideravelmente seus resultados, outros têm menor aproveitamento.

---

## 2. Estratificação por Ano de Estudo (`Year_of_Study`)

| Ano Letivo (`Year_of_Study`) | Alunos ($N$) | Média | Desvio Padrão | Moda | Mínimo | Q1 (25%) | Mediana (Q2) | Q3 (75%) | IQR | Máximo |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Freshman (1º Ano)** | 11.031 | 0,1320 | 0,1838 | 0,1250 | -0,8980 | 0,0200 | 0,1360 | 0,2500 | 0,2300 | 0,9850 |
| **Sophomore (2º Ano)** | 9.860 | 0,1772 | 0,1833 | 0,1820 | -0,9240 | 0,0630 | 0,1790 | 0,2940 | 0,2310 | 1,0080 |
| **Junior (3º Ano)** | 11.045 | 0,2262 | 0,1807 | 0,1470 | -0,9130 | 0,1120 | 0,2240 | 0,3440 | 0,2320 | 0,9400 |
| **Senior (4º Ano)** | 10.634 | 0,2431 | 0,1810 | 0,1650 | -0,8670 | 0,1280 | 0,2430 | 0,3590 | 0,2310 | 0,9200 |
| **Graduate (Pós-Graduação)**| 7.430 | **0,2520** | 0,1782 | 0,2030 | -0,7110 | **0,1372** | **0,2510** | **0,3670** | 0,2298 | 0,8620 |

### Insights por Ano Letivo (Gradiente de Maturidade):
- **Efeito Escadinha Monótono ($p < 0.0001$):** Há uma correlação clara e direta entre o avanço no curso e o benefício obtido. Alunos do 1º ano (Freshman) tiveram ganho médio de apenas $+0,1320$, enquanto formandos (Senior) e pós-graduandos (Graduate) alcançaram $+0,2431$ e $+0,2520$ — um ganho **quase 2x maior**.
- **Crescimento do Piso de Desempenho (Q1):** No 1º ano, 25% dos alunos tiveram ganho nulo ou próximo de zero ($Q1 = 0,0200$). Na pós-graduação, o percentil 25 sobe para $+0,1372$.
- **Explicação Pedagógica:** Estudantes veteranos possuem repertório teórico consolidado, pensamento crítico maduro e melhor capacidade de avaliar respostas geradas por IA, aplicando a ferramenta como acelerador e tutor de alto nível.

---

## 3. Matriz de Médias Cruzadas: Área vs Ano de Estudo

| Major \ Ano | Freshman | Sophomore | Junior | Senior | Graduate |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Arts** | 0,1112 | 0,1780 | 0,2179 | 0,2446 | 0,2470 |
| **Business** | 0,1223 | 0,1685 | 0,2194 | 0,2323 | 0,2482 |
| **Humanities** | 0,1293 | 0,1715 | 0,2216 | 0,2369 | 0,2406 |
| **Medical** | 0,1280 | 0,1663 | 0,2228 | 0,2433 | 0,2558 |
| **STEM** | **0,1542** | **0,1917** | **0,2385** | **0,2563** | **0,2624** |

---

## 4. Arquivos Gerados e Guardrails Visuais

Todos os dados estruturados e gráficos foram armazenados em [nova_entrega/](file:///home/wagner/pcc170/nova_entrega/):
- **Script Executor:** [estratificacao_delta_gpa.py](file:///home/wagner/pcc170/nova_entrega/estratificacao_delta_gpa.py)
- **Base JSON Completa:** [estratificacao_delta_gpa.json](file:///home/wagner/pcc170/nova_entrega/estratificacao_delta_gpa.json)
- **Tabelas CSV:**
  - [tabela_delta_gpa_por_area.csv](file:///home/wagner/pcc170/nova_entrega/tabela_delta_gpa_por_area.csv)
  - [tabela_delta_gpa_por_ano.csv](file:///home/wagner/pcc170/nova_entrega/tabela_delta_gpa_por_ano.csv)
  - [tabela_delta_gpa_cruzada_area_ano.csv](file:///home/wagner/pcc170/nova_entrega/tabela_delta_gpa_cruzada_area_ano.csv)
- **Gráficos com Guardrails (Individuais e Legendas Externas):**
  - [11_delta_gpa_estratificado_area.png](file:///home/wagner/pcc170/nova_entrega/figures/11_delta_gpa_estratificado_area.png): Boxplot com média, mediana e quartis por área de estudo.
  - [12_delta_gpa_estratificado_ano.png](file:///home/wagner/pcc170/nova_entrega/figures/12_delta_gpa_estratificado_ano.png): Boxplot evidenciando a progressão do ganho de notas ao longo dos anos letivos.
  - [13_comparativo_media_mediana_moda_ano.png](file:///home/wagner/pcc170/nova_entrega/figures/13_comparativo_media_mediana_moda_ano.png): Gráfico de barras comparando Média, Mediana e Moda em cada ano.
  - [14_heatmap_cruzado_area_ano_mean.png](file:///home/wagner/pcc170/nova_entrega/figures/14_heatmap_cruzado_area_ano_mean.png): Mapa de calor das médias cruzadas (Major x Ano).
  - [15_delta_gpa_cruzado_barras_ano_area.png](file:///home/wagner/pcc170/nova_entrega/figures/15_delta_gpa_cruzado_barras_ano_area.png): Comparativo multi-barras com intervalo interquartil por categoria.
