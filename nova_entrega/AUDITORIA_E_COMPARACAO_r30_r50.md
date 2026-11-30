# Auditoria estatística: 30 versus 50 alunos por combinação

## Resumo executivo

A rodada de **50 alunos por célula já existia** nesta pasta. Ela foi preservada e auditada: há 400 identificadores distintos, 50 em cada uma das oito combinações, reproduzidos a partir do CSV e da semente 123. A rodada de 30 é um **subconjunto integral** da de 50: são os mesmos 240 alunos mais 160 adicionais. Portanto, os resultados não são duas replicações independentes.

O contraste do estudo tradicional A é positivo nas duas amostras. O contraste de GenAI B na amostra de 50 é +0,0395, com p nominal de 0,023; porém, **p ajustado por Holm para os sete contrastes é 0,138**. A conclusão apropriada é exploratória, não uma demonstração de benefício causal ou de um efeito confirmado. Todas as estimativas descrevem o arquivo disponível, não necessariamente uma população real de estudantes.

## 1. Dados e desenho

- Fonte: [CSV original](../csv/ai_student_impact_dataset.csv), com 50.000 registros. A subpopulação analisada contém 3.279 registros STEM/Junior, com identificadores únicos.
- Resposta: GPA pós-semestre menos GPA pré-semestre. Cortes calculados no subgrupo: A = 10,91 h de estudo tradicional, B = 7,46 h de GenAI e C = 4 na escala de ansiedade. Em cada fator, valores menores que o corte são `-`; iguais ou maiores são `+`.
- O sorteio é sem reposição dentro de cada célula e reinicia `random_state=123` em cada uma. A mesma regra e a ordem do arquivo reproduzem as duas amostras; os 30 aparecem entre os 50 em cada célula. A reutilização da mesma semente não justifica afirmar que os sorteios entre células são independentes; a simulação de sensibilidade abaixo usa um gerador único com sorteios sucessivos.
- A, B e C são **características observadas**, não tratamentos atribuídos aleatoriamente. O sorteio aleatório dos registros não elimina confundimento, causalidade reversa nem viés de seleção. A origem, representatividade e eventual natureza sintética da base devem ser verificadas na documentação da fonte; o CSV, sozinho, não as comprova.
- Balancear por célula muda a ponderação: os contrastes representam médias igualmente ponderadas das oito células, não o efeito bruto na composição original. A dicotomização também descarta informação e torna os resultados dependentes dos cortes.

### Disponibilidade e médias no arquivo completo

| A | B | C | Disponíveis | Média ΔGPA completa | Média r=30 | Média r=50 |
|---|---|---|---:|---:|---:|---:|
| − | − | − | 356 | 0,1726 | 0,1427 | 0,1516 |
| + | − | − | 376 | 0,2822 | 0,3020 | 0,3140 |
| − | + | − | 244 | 0,2009 | 0,1701 | 0,1716 |
| + | + | − | 237 | 0,3157 | 0,3184 | 0,3451 |
| − | − | + | 396 | 0,1717 | 0,1872 | 0,1692 |
| + | − | + | 511 | 0,2989 | 0,2625 | 0,2703 |
| − | + | + | 643 | 0,1816 | 0,2031 | 0,2148 |
| + | + | + | 516 | 0,3084 | 0,3277 | 0,3316 |

As frações amostradas em r=50 vão de **7,8% a 21,1%**, portanto não são uniformes. A média ponderada pela composição original do subgrupo é 0,2404; a média da amostra balanceada r=50 é 0,2460. Elas têm ponderações diferentes.

## 2. Comparação dos sete contrastes

Os contrastes são diferenças entre médias de níveis codificados, ponderadas igualmente entre as demais combinações. Os ICs abaixo são **individuais**, calculados com variância residual comum da ANOVA; não são intervalos simultâneos.

| Termo | r=30 efeito [IC 95%] | p nominal | r=50 efeito [IC 95%] | p nominal | p Holm r=50 | Contraste nas 8 células completas |
|---|---|---:|---|---:|---:|---:|
| A | +0,1269 [0,0853; 0,1685] | <0,000001 | +0,1384 [0,1044; 0,1724] | <0,000001 | <0,000001 | +0,1196 |
| B | +0,0313 [−0,0104; 0,0729] | 0,1402 | +0,0395 [0,0055; 0,0735] | 0,0230 | 0,1381 | +0,0203 |
| AB | +0,0096 [−0,0320; 0,0512] | 0,6492 | +0,0067 [−0,0273; 0,0407] | 0,6989 | 1,0000 | +0,0012 |
| C | +0,0118 [−0,0298; 0,0534] | 0,5763 | +0,0009 [−0,0331; 0,0349] | 0,9583 | 1,0000 | −0,0027 |
| AC | −0,0269 [−0,0685; 0,0147] | 0,2036 | −0,0295 [−0,0635; 0,0045] | 0,0892 | 0,4458 | +0,0074 |
| BC | +0,0093 [−0,0323; 0,0510] | 0,6583 | +0,0139 [−0,0201; 0,0479] | 0,4216 | 1,0000 | −0,0106 |
| ABC | +0,0151 [−0,0266; 0,0567] | 0,4767 | +0,0011 [−0,0329; 0,0351] | 0,9477 | 1,0000 | −0,0014 |

A correção Holm considera os sete contrastes como uma família e não corrige escolhas anteriores de variáveis, subgrupo, cortes ou sucessivas análises. Se B fosse hipótese única pré-especificada, o p nominal teria outra interpretação; não há evidência dessa pré-especificação nos arquivos revisados. A leitura de “efeito real” nos relatórios anteriores é forte demais. A não significância das interações **não prova que sejam zero**, nem confirma aditividade ou equivalência.

O erro-padrão comum caiu de 0,02111 para 0,01730; a margem do IC individual caiu de 0,04160 para 0,03401 (**18,3%**). Essa é a variação observada, não uma garantia para qualquer sorteio. Como as amostras são aninhadas, mudanças nas estimativas e nos p-valores não podem ser interpretadas como confirmação independente; sobreposição de ICs tampouco é teste formal da diferença entre rodadas.

Em r=50, a ANOVA original apresenta F global 10,4234, p ≈ 5,10×10⁻¹², R² = 15,69% e 392 graus de liberdade residuais. O valor R² é descritivo para a amostra balanceada e não significa que o modelo seja causal ou que preveja bem fora da base.

## 3. Pressupostos e sensibilidade

- Shapiro-Wilk nos resíduos: p=0,0083 para r=30 e p=0,000165 para r=50. Rejeita-se a normalidade exata nesses testes; o tamanho e o balanceamento podem ajudar a aproximação, mas não garantem sua validade.
- Levene: p=0,4755 e p=0,1977, respectivamente. Não rejeitar igualdade de variâncias **não a comprova**. No subgrupo completo, a memória de variâncias relata Levene p≈0,000051, indicando heterogeneidade detectável; não há contradição necessária, pois as amostras são menores.
- Como verificação adicional, foi usado contraste com variâncias separadas por célula e graus de liberdade aproximados de Welch. Para r=50, p de A ≈ 1,58×10⁻¹⁴ e de B = 0,02304, ambos **sem ajuste multiplicativo**. Com n igual por célula, o erro-padrão deste contraste coincide algebricamente com o da variância comum; a diferença está nos graus de liberdade. Não é uma confirmação independente.
- Os testes e intervalos originais usam modelo de observações independentes, sem correção para população finita. Como as frações são relevantes e a semente é reiniciada em cada célula, devem ser tratados como aproximações condicionadas a essas suposições. Uma correção para amostragem sem reposição dependeria de explicitar o alvo e o mecanismo conjunto de sorteio.
- Há 396 observações com GPA pós igual a 4 no subgrupo (**12,08%**). O teto limita ganhos possíveis, especialmente para GPA pré elevado; convém examinar GPA inicial e sensibilidade ao teto, sem interpretar ajuste como prova causal.

### Estabilidade em novos sorteios do arquivo

Foram simulados **2.000 sorteios** sem reposição por célula, com gerador `default_rng(20261129)`. Para cada sorteio de 50, os primeiros 30 formam a amostra aninhada. A referência é a própria base finita de 3.279 registros, não uma amostra externa. Cada rodada calcula p nominal e ajuste Holm dos sete contrastes.

| Métrica para B | r=30 | r=50 |
|---|---:|---:|
| Contraste positivo | 81,70% | 89,50% |
| p nominal < 0,05 | 12,70% | 18,40% |
| p Holm < 0,05 | 3,20% | 4,75% |
| Percentis 2,5%, 50%, 97,5% dos contrastes | −0,0267; +0,0209; +0,0621 | −0,0136; +0,0204; +0,0521 |

Essas frequências mostram sensibilidade aos alunos selecionados neste arquivo e neste procedimento; **não são potência confirmatória** nem probabilidade de a hipótese ser verdadeira. O erro de Monte Carlo é da ordem de um ponto percentual ou menos para as proporções mostradas. O contraste B de +0,0395 no sorteio preservado é maior que o contraste +0,0203 calculado com todas as células.

## 4. Revisão crítica das memórias e figuras anteriores

1. **Exploração global e estratificação.** [Relatório geral](RELATORIO_ANALISE_ESTATISTICA.md) informa percentuais de área inconsistentes com o CSV: STEM 30,12%, Business 25,08%, Humanities 19,99%, Medical 12,95% e Arts 11,87%. [Relatório de estratificação](RELATORIO_ESTRATIFICACAO_DELTA_GPA.md) contém valores cruzados divergentes da [tabela cruzada](tabela_delta_gpa_cruzada_area_ano.csv): por exemplo, STEM/Junior é 0,2404, não 0,2385; Medical/Freshman é 0,1352, não 0,1280. As diferenças entre anos são transversais: não demonstram evolução dos mesmos alunos nem eficácia de IA.
2. **Distribuições.** [Relatório de PDFs](RELATORIO_PDF_E_PROJETO_FATORIAL.md) e [JSON correspondente](analise_pdf_fatores_stem_junior.json) divergem na moda de ΔGPA: 0,147 versus 0,230; os métodos de arredondamento também diferem entre scripts. Uma moda de variável arredondada é sensível à precisão. O teste KS no [script](analise_pdf_projeto_fatorial.py) usa parâmetros ajustados nos próprios dados; o p usual de KS não é calibrado para esse ajuste. Ansiedade é ordinal discreta: KDE é suavização visual, não uma densidade contínua comprovada. Ajuste Gamma tampouco é validado apenas por esse KS, sobretudo com limite em 40 horas.
3. **Correlações.** No subgrupo, Pearson B–ΔGPA = −0,0618 e Spearman = +0,0223 (p=0,2021), conforme [memória de correlação](RELATORIO_COVARIANCIA_CORRELACAO.md); o relatório de PDFs informa Spearman −0,0585, incompatível com o CSV. A correlação parcial ajusta linearmente as outras variáveis incluídas, mas não isola uma relação “pura” nem demonstra que a associação bruta seja espúria por um mecanismo específico. Correlação do produto padronizado A×B×C com a resposta não testa, por si só, a interação tríplice ajustada aos termos inferiores.
4. **Variância e amplitudes.** Na [memória de variâncias](RELATORIO_VARIANCIA_AMPLITUDE.md), A−B+C+ possui maior variância (0,0459), mas **não** a maior amplitude: A−B+C− tem 1,561 contra 1,467. Na [figura 29](figures/29_variancia_amostral_8_tratamentos.png), a linha chamada “pooled” é a variância global de ΔGPA, não a variância residual agrupada dentro das células, conforme o [código](analise_variancia_amplitude.py). Razões entre variâncias não garantem validade dos testes.
5. **Outliers.** [Memória de outliers](RELATORIO_OUTLIERS_E_IMPACTO.md) identifica 158 valores de horas de GenAI acima da cerca de Tukey e 57 valores extremos de ΔGPA. Isso é útil para análise de sensibilidade, mas uma cerca não comprova erro, legitimidade ou diagnóstico de burnout. Remover observações conforme preditores e resposta altera a população analisada; resultados “sem outliers” não demonstram efeito nulo. A mediana é robusta a extremos, mas não imutável, e recálculo de cortes pode mudar classificações.
6. **Interpretação das figuras.** As figuras 47–63 descrevem amostras sorteadas; figuras exploratórias 21–46 usam o subgrupo completo, e figuras 01–20 frequentemente usam outros conjuntos. Não se devem misturar seus tamanhos amostrais ou interpretar p-valores do conjunto completo como se viessem dos 600 pontos exibidos em alguns gráficos. Barras de IC individuais e Pareto nominal não substituem teste direto da interação nem ajuste multiplicativo.

## 5. Arquivos e reprodução

- [Amostra de 30 por célula](amostra_experimental_240_alunos.csv) e [amostra de 50 por célula](amostra_experimental_400_alunos.csv).
- [ANOVA r=30](tabela_anova_projeto_fatorial_2k_r30.csv), [ANOVA r=50](tabela_anova_projeto_fatorial_2k_r50.csv) e [comparação visual existente](figures/63_comparativo_r30_vs_r50_efeitos_ic95.png).
- [Auditoria reproduzível](auditar_comparacao_r30_r50.py): lê o CSV e as amostras preservadas, verifica identificadores, colunas, fatores, contrastes e p-valores publicados, recalcula a sensibilidade e não sobrescreve os resultados anteriores.

Na raiz do projeto, no ambiente com NumPy, pandas e SciPy instalados:

```bash
.venv/bin/python nova_entrega/auditar_comparacao_r30_r50.py
```

Foram usadas as versões NumPy 2.5.4, pandas 3.1.0 e SciPy 1.18.1. As sementes tornam o procedimento reproduzível no ambiente indicado; mudanças nas bibliotecas ou na ordem de entrada podem alterar o sorteio.
