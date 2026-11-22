# Diagnóstico de variância, resíduos e sensibilidades

## Escopo e método

Esta etapa complementa a análise observacional da coorte STEM + Junior (n=3.279). A resposta é ΔGPA = GPA pós − GPA pré. No modelo fatorial principal, A=+1 representa uso passivo (Copywriting/Drafting ou Direct_Answer_Generation), B=+1 ansiedade acima da mediana (>4) e C=+1 estudo tradicional acima da mediana (>10,91 h/semana). Os contrastes seguem a codificação fatorial e dão o mesmo peso às oito células, não o peso proporcional ao tamanho de cada célula.

Os resultados são associações observacionais. Os intervalos bootstrap são percentis nominais de 95%, obtidos por reamostragem dentro das células; os testes HC3 usam correção de Holm dentro da família indicada. As premissas de independência entre estudantes e a natureza real ou sintética da base não foram verificadas.

## Dispersão e resíduos

O modelo fatorial saturado reproduz as médias das células. A decomposição é SST=122,3768, SSR=15,7882 e SSE=106,5886 (R²=0,1290). Os resíduos têm mínimo −1,0050, máximo 0,5680, assimetria −0,1365 e curtose em excesso 0,6636. O QQ plot mostra desvio de normalidade sobretudo na cauda inferior.

| Diagnóstico | Resultado | Leitura |
|---|---:|---|
| Shapiro–Wilk dos resíduos individuais | W=0,9957; p=3,29×10⁻⁸ | Rejeição formal de normalidade; com n grande, interpretar junto ao QQ plot e à magnitude dos desvios. |
| Brown–Forsythe entre as oito células | F=4,7343; p=2,65×10⁻⁵ | Evidência de dispersões diferentes entre células. |
| GPA pós igual a 4,0 | 12,08% | Há concentração no teto; sua contribuição aos resíduos é possível, mas não foi demonstrada como causa. |
| Distância de Cook acima de 4/n | 176 observações; limiar=0,00122 | Regra de triagem, não critério de exclusão. Nenhuma observação foi removida automaticamente. |

HC3 foi usado para os erros-padrão e testes sob heterocedasticidade; isso não elimina a heterocedasticidade nem resolve possível dependência entre alunos.

O maior desvio-padrão é da célula **ab** (0,2357), mas ela responde por 9,70% da SSE. A célula **(1)** tem DP menor (0,1719), porém responde por 18,46% da SSE devido também ao seu tamanho (n=667). Portanto, dispersão individual, erro-padrão da média e contribuição total à soma de quadrados são medidas distintas.

| Célula (Yates) | n | DP de ΔGPA | Parcela da SSE |
|---|---:|---:|---:|
| (1) | 667 | 0,1719 | 18,46% |
| ab | 187 | 0,2357 | 9,70% |
| Demais células | — | 0,1698–0,1979 | 5,41%–18,36% |

Uma observação da célula **a** tem resíduo −1,0050, resíduo studentizado −5,5807 e distância de Cook 0,01863. Ela permanece na análise: a lista de maiores influências é material para revisão, não justificativa suficiente para exclusão.

## Modelos complementares

### ANCOVA com GPA pré

Foi ajustado `Delta_GPA ~ A * B * C + Pre_Semester_GPA`, com erros HC3. Após Holm para os sete contrastes fatoriais, A (−0,0763; p-ajustado=5,95×10⁻²¹), C (+0,1211; p-ajustado=2,21×10⁻⁵⁰) e AB (−0,0224; p-ajustado=0,0233) permanecem associados à resposta. B tem p-ajustado=0,1061; AC, BC e ABC também não passam o ajuste.

O coeficiente de GPA pré é −0,0509 (EP HC3=0,0064; p=1,86×10⁻¹⁵). ΔGPA contém GPA pré por construção, pois é a diferença entre GPA pós e GPA pré; a associação inversa também aparece descritivamente (Pearson r=−0,1281; Spearman ρ=−0,1475). Assim, o ajuste por GPA pré pode refletir, em parte, essa relação matemática e regressão à média. Não deve ser interpretado automaticamente como controle causal.

### Ansiedade e estudo contínuos

O modelo exploratório `Delta_GPA ~ A * Anxiety_c + Study_c` centraliza ansiedade e horas de estudo nas respectivas médias. O contraste passivo−ativo estimado na ansiedade média é −0,0757 (IC95% HC3 [−0,0904; −0,0610]; p-Holm=3,06×10⁻²³). Para cada nível de ansiedade, a associação média estimada é −0,0050 ponto de ΔGPA (IC95% [−0,0084; −0,0017]; p-Holm=0,0033). Cada hora adicional de estudo associa-se a +0,0140 ponto (IC95% [0,0129; 0,0152]; p-Holm=1,34×10⁻¹¹³). A diferença entre as inclinações de ansiedade para os níveis de A é −0,0129 (IC95% [−0,0196; −0,0062]; p-Holm=0,00034).

Esses coeficientes são associações condicionais à especificação, não efeitos causais. O R² contínuo (0,1807) não é uma comparação direta de desempenho com o R² do fatorial binário (0,1290) ou da ANCOVA (0,1453), pois os preditores e graus de liberdade diferem.

## Sensibilidades fatoriais

Os ICs abaixo são bootstrap percentis nominais de 95%; os p-valores ajustados são Holm para os sete efeitos dentro de cada cenário.

| Cenário | n | Efeito A | Efeito B | Efeito C | Interação AB |
|---|---:|---:|---:|---:|---:|
| Medianas; A inclui os dois usos passivos | 3.279 | −0,0772 | −0,0175 | +0,1211 | −0,0226 |
| Apenas quartis extremos de B e C | 848 | −0,0672 | −0,0426 | +0,1952 | −0,0460 |
| Medianas; A passivo apenas para resposta direta | 3.279 | −0,1112 | −0,0365 | +0,1302 | −0,0411 |

No cenário principal, A, C e AB passam Holm; B não (p-ajustado=0,1071). Nos dois cenários de sensibilidade, A, B, C e AB passam Holm. Os resultados de quartis vêm de uma população selecionada para as caudas de ansiedade e estudo; a definição restrita de A também altera o grupo de referência. Essas análises, portanto, mudam os estimandos e não substituem o resultado principal. AC, BC e ABC não passam Holm nos três cenários.

## Arquivos reproduzíveis

- Script principal: [analise_observacional.py](./analise_observacional.py).
- Tabelas: [diagnosticos_modelo.csv](./analise_observacional/dados/diagnosticos_modelo.csv), [celulas_yates.csv](./analise_observacional/dados/celulas_yates.csv), [ancova_efeitos_hc3.csv](./analise_observacional/dados/ancova_efeitos_hc3.csv), [regressao_continua_hc3.csv](./analise_observacional/dados/regressao_continua_hc3.csv), [sensibilidade_fatorial.csv](./analise_observacional/dados/sensibilidade_fatorial.csv) e [metadados_execucao.csv](./analise_observacional/dados/metadados_execucao.csv).
- Figuras: [diagnósticos de resíduos](./analise_observacional/figuras/03_diagnosticos_residuos.png), [resíduos por célula](./analise_observacional/figuras/04_residuos_por_celula.png), [dispersão versus SSE](./analise_observacional/figuras/07_dispersao_vs_sse.png) e [sensibilidade fatorial](./analise_observacional/figuras/08_sensibilidade_fatorial.png).

Reexecução a partir da raiz do repositório: `.venv/bin/python entrega3/analise_observacional.py`.
