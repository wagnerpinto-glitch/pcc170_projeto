# Relatório final — análise fatorial 2³ com blocos naturais

**Projeto:** Associação entre estudo tradicional, uso de GenAI, ansiedade e variação do GPA  
**Autor:** Wagner Tironi Pinto  
**Orientador:** Carlos Henrique Gomes Ferreira  
**Disciplina:** PCC170 — Planejamento de Experimentos  
**Base:** *AI Impact on Students* · SHA-256 `4d911088c4b12d60a450a9acae6b606f4119ebbb48679518e427a4fc00778472`  
**Análise apresentada:** 70 observações por combinação fatorial

## Resumo

Este estudo caracteriza a associação entre estudo tradicional, uso de inteligência artificial generativa (GenAI), ansiedade em exames e variação do desempenho acadêmico em estudantes STEM do terceiro ano. A resposta foi definida como `GPA_Delta = Post_Semester_GPA - Pre_Semester_GPA`. Foram analisadas oito combinações de um arranjo fatorial 2³, com 70 observações por combinação (N=560), e `Primary_Use_Case` foi incluído como fator de bloqueio observacional. O modelo com blocos explicou 17,78% da variação observada e apresentou MSE residual de 0,030396, 3,73% menor que o modelo fatorial sem blocos. O teste conjunto dos sete termos fatoriais, ajustado pelos blocos, foi significativo, F(7,548)=13,095, p<0,001. Os efeitos ajustados de estudo tradicional e uso de GenAI foram positivos; ansiedade e as interações não atingiram significância de 5%. A análise dos resíduos apontou desvio de normalidade e evidência limítrofe de heterocedasticidade no teste de Breusch–Pagan. Como os dados são observacionais, não houve atribuição aleatória nem ordem experimental registrada. Assim, os resultados são associações entre grupos, não efeitos causais, e as 70 observações por combinação não comprovam 70 réplicas experimentais independentes.

**Palavras-chave:** planejamento fatorial; arranjo 2³; blocagem; análise de resíduos; dados observacionais.

## 1. Introdução

O uso de ferramentas de GenAI no ensino superior motiva investigar como o desempenho acadêmico se associa ao tempo de estudo tradicional, à intensidade de uso dessas ferramentas e à ansiedade em exames. Neste trabalho, essas variáveis são organizadas como três fatores em dois níveis, conforme a estrutura introdutória de um planejamento fatorial completo.

O objetivo é analisar, para a amostra de 70 observações por combinação, as associações dos efeitos principais e das interações com a variação do GPA, considerando o caso de uso principal da IA como bloco natural. A hipótese de trabalho é que maior estudo tradicional esteja associado a maior variação do GPA; a associação do uso de GenAI pode ser adicional, e a ansiedade pode estar associada à resposta ou modificar as demais relações.

Essa formulação é uma hipótese associativa. Os fatores foram medidos nos estudantes, e não atribuídos pelo pesquisador; portanto, o delineamento observado não permite interpretar os contrastes como efeitos causais de tratamentos.

## 2. Análise Exploratória dos Dados (AED)

A base completa contém 50.000 registros. A coorte de estudantes STEM do terceiro ano contém 3.279 observações. As estatísticas descritivas abaixo caracterizam essa coorte e antecedem os resultados fatoriais; a análise inferencial apresentada nas seções seguintes utiliza exclusivamente a amostra com 70 observações por combinação.

| Variável | n | Média | DP | Mediana | Q1 | Q3 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GPA pré | 3.279 | 3,1422 | 0,4843 | 3,2080 | 2,8290 | 3,5170 |
| GPA pós | 3.279 | 3,3826 | 0,4979 | 3,4670 | 3,0555 | 3,7980 |
| Delta GPA | 3.279 | 0,2404 | 0,1932 | 0,2400 | 0,1230 | 0,3650 |
| Estudo tradicional (h/semana) | 3.279 | 11,0380 | 5,2886 | 10,9100 | 7,3300 | 14,4750 |
| Uso de GenAI (h/semana) | 3.279 | 10,4197 | 9,6543 | 7,4600 | 3,0900 | 14,7400 |
| Ansiedade em exames (escala 1–10) | 3.279 | 4,4218 | 2,2287 | 4,0000 | 3,0000 | 6,0000 |

![Distribuição da resposta Delta GPA](figures/03_distribuicao_delta_gpa.png)

![Distribuição do GPA pré e pós](figures/02_densidade_pre_vs_post_gpa.png)

![Matriz de correlação da coorte](figures/01_matriz_correlacao.png)

As distribuições e associações exploratórias servem para contextualizar a resposta e a definição dos fatores. Elas não substituem o ajuste fatorial e não estabelecem causalidade.

## 3. Materiais e métodos

### 3.1 Fonte, unidade observacional e resposta

A fonte é a base *AI Impact on Students*, atribuída no projeto a Lavesh Jadon e publicada no Kaggle. A unidade observacional é um estudante distinto, identificado por `Student_ID`. Cada linha contém medidas observadas do estudante; não corresponde a uma execução de tratamento atribuída em experimento controlado.

A resposta foi calculada como:

`GPA_Delta = Post_Semester_GPA - Pre_Semester_GPA`.

O arquivo de dados utilizado está identificado pelo hash SHA-256 indicado no cabeçalho. A versão/data de obtenção e a referência primária da base não constam nos arquivos locais e devem ser confirmadas antes da submissão definitiva.

### 3.2 Ambiente computacional

A execução foi realizada em Python 3.12.3, em Linux, com NumPy 2.5.4, pandas 3.1.0, SciPy 1.18.1, statsmodels 0.15.0, Matplotlib 3.11.2 e seaborn 0.13.2. O pipeline e os scripts de análise estão no diretório `nova_entrega`.

### 3.3 Fatores e níveis

Os três fatores foram dicotomizados pelos valores medianos da coorte STEM/Júnior:

| Fator | Variável | Nível baixo (−) | Nível alto (+) | Corte |
| --- | --- | --- | --- | ---: |
| A | Estudo tradicional (h/semana) | < 10,91 | ≥ 10,91 | 10,91 |
| B | Uso de GenAI (h/semana) | < 7,46 | ≥ 7,46 | 7,46 |
| C | Ansiedade em exames (1–10) | < 4,00 | ≥ 4,00 | 4,00 |

O cruzamento dos três fatores contém 2³=8 combinações. A ordem de Yates é utilizada somente para identificar e apresentar as combinações; não representa sequência de execução.

| Yates | A | B | C | n | Média de Delta GPA | DP |
| --- | :-: | :-: | :-: | ---: | ---: | ---: |
| (1) | − | − | − | 70 | 0,1440 | 0,1536 |
| a | + | − | − | 70 | 0,2908 | 0,1495 |
| b | − | + | − | 70 | 0,1669 | 0,2072 |
| ab | + | + | − | 70 | 0,3427 | 0,1663 |
| c | − | − | + | 70 | 0,1663 | 0,1703 |
| ac | + | − | + | 70 | 0,2582 | 0,1712 |
| bc | − | + | + | 70 | 0,2087 | 0,2026 |
| abc | + | + | + | 70 | 0,3180 | 0,1916 |

### 3.4 Blocagem, aleatorização e registro

`Primary_Use_Case` foi tratado como bloco natural observacional, com cinco categorias: Copywriting/Drafting (71 estudantes), Debugging/Troubleshooting (296), Direct_Answer_Generation (67), Ideation (64) e Summarizing_Reading (62). Cada categoria contém as oito combinações fatoriais, mas as contagens por bloco e combinação são desiguais, variando de 4 a 45 observações.

Os blocos não foram definidos antes de um experimento nem atribuídos aleatoriamente. Da mesma forma, A, B e C são características observadas, e não tratamentos manipulados. A ordem experimental original não está disponível. O índice das linhas do CSV representa somente a ordem de processamento da análise; não deve ser interpretado como sequência experimental nem utilizado para inferir tendência temporal ou autocorrelação.

### 3.5 Modelo e procedimentos

Foi ajustado por mínimos quadrados o modelo fatorial completo com efeitos fixos para os cinco níveis do bloco:

`GPA_Delta ~ C(Primary_Use_Case) + A * B * C`.

Os sete termos fatoriais (A, B, C, AB, AC, BC e ABC) foram avaliados conjuntamente, controlando as diferenças entre blocos. Os efeitos estão expressos como contraste entre nível alto e nível baixo, ajustado pelos demais termos e pelos blocos. São apresentados intervalos de confiança de 95% e testes bilaterais, com nível de referência α=0,05. A comparação do MSE com o modelo sem blocos descreve a alteração do erro residual após incluir os indicadores de bloco; não é uma estimativa causal do efeito de blocar.

Os diagnósticos foram calculados sobre os resíduos do mesmo modelo fatorial bloqueado, sem covariáveis adicionais. Foram examinados gráficos de resíduos versus ajustados, resíduos por combinação, gráfico Q–Q, variação entre blocos e testes de Shapiro–Wilk, Levene e Breusch–Pagan.

## 4. Resultados da análise fatorial bloqueada

### 4.1 Ajuste e teste conjunto

Na amostra de N=560 (70 observações em cada combinação), a média de Delta GPA foi 0,2370. O modelo com blocos apresentou R²=17,78%, R² ajustado=16,13%, MSE residual=0,030396 e RMSE=0,17435. O teste conjunto dos sete termos fatoriais, condicionado aos blocos, foi F(7,548)=13,095, p=1,23×10⁻¹⁵. Esse resultado indica associação global entre a classificação fatorial e a resposta dentro do modelo; não demonstra causalidade.

| Termo | Efeito ajustado (Delta GPA) | IC 95% | p-valor | Interpretação a α=0,05 |
| --- | ---: | ---: | ---: | --- |
| A — Estudo tradicional | +0,1304 | [0,1014; 0,1594] | <0,001 | Associação positiva significativa |
| B — Uso de GenAI | +0,0450 | [0,0160; 0,0740] | 0,0024 | Associação positiva significativa |
| AB — Estudo × GenAI | +0,0073 | [−0,0217; 0,0363] | 0,6204 | Não significativo |
| C — Ansiedade | −0,0036 | [−0,0326; 0,0255] | 0,8094 | Não significativo |
| AC — Estudo × ansiedade | −0,0288 | [−0,0578; 0,0003] | 0,0523 | Não significativo a 5%; limítrofe |
| BC — GenAI × ansiedade | +0,0030 | [−0,0260; 0,0319] | 0,8414 | Não significativo |
| ABC — Interação tripla | −0,0089 | [−0,0380; 0,0201] | 0,5457 | Não significativo |

![Efeitos principais na amostra r=70](figures/64_fatorial_r70_efeitos_principais.png)

![Interação estudo × ansiedade na amostra r=70](figures/85_fatorial_r70_interacao_a_vs_c.png)

Condicionalmente ao modelo e aos blocos, o nível alto de estudo tradicional esteve associado a aumento estimado de 0,1304 ponto em Delta GPA em relação ao nível baixo. Para o uso de GenAI, a diferença estimada foi +0,0450. Esses contrastes são ajustados e associativos. A interação A×C apresentou p=0,0523 e intervalo de 95% que inclui zero; portanto, não é classificada como estatisticamente significativa ao nível de 5%, apesar da proximidade do limiar.

### 4.2 Contribuição da blocagem para o ajuste

| Modelo | R² | MSE residual |
| --- | ---: | ---: |
| Fatorial sem blocos | 13,97% | 0,031574 |
| Fatorial com cinco blocos naturais | 17,78% | 0,030396 |

A inclusão dos blocos elevou o R² em 3,81 pontos percentuais e reduziu o MSE residual em 3,73%. A redução quantifica a melhora descritiva do ajuste nesta amostra, não uma redução experimentalmente comprovada do erro nem um efeito causal da blocagem. Os tamanhos desiguais dos blocos e das células dentro dos blocos também devem ser considerados.

![Médias das combinações por bloco natural](figures/98_variacao_entre_blocos_tratamentos_r70.png)

![Cobertura das combinações fatoriais nos blocos](figures/90_blocagem_heatmap_bloco_tratamento_r70.png)

## 5. Diagnósticos dos resíduos

Os diagnósticos abaixo correspondem aos resíduos do modelo `GPA_Delta ~ C(Primary_Use_Case) + A * B * C`.

| Diagnóstico | Estatística | p-valor | Avaliação |
| --- | ---: | ---: | --- |
| Shapiro–Wilk | W=0,9851 | 0,000017 | Evidência de desvio da normalidade |
| Levene, resíduos por combinação | F=0,7533 | 0,6268 | Sem evidência de variâncias diferentes a 5% |
| Breusch–Pagan, versus ajustados | LM=3,7807 | 0,0518 | Limítrofe; não rejeita a 5%, mas requer cautela |

![Resíduos versus valores ajustados](figures/94_residuos_vs_ajustados_blocagem_r70.png)

![Resíduos por combinação fatorial](figures/95_residuos_por_combinacao_fatorial_blocagem_r70.png)

![Gráfico Q–Q dos resíduos padronizados](figures/96_qq_residuos_blocagem_r70.png)

![Resíduos pela ordem de processamento do CSV, não pela ordem experimental](figures/97_residuos_ordem_registros_blocagem_r70.png)

![Painel de diagnósticos com ordem experimental indisponível](figures/99_painel_diagnosticos_residuos_r70.png)

![Inspeção visual da dispersão dos resíduos](figures/100_painel_homoscedasticidade_residuos_r70.png)

O teste de Shapiro–Wilk rejeita a hipótese de normalidade dos resíduos. A inspeção do gráfico Q–Q deve, portanto, ser interpretada em conjunto com essa evidência; não se afirma que os resíduos sejam normais. Levene não detectou diferenças de dispersão entre combinações ao nível de 5%. O p-valor de Breusch–Pagan, 0,0518, está muito próximo desse limiar: embora não haja rejeição formal a α=0,05, a evidência é limítrofe e não permite afirmar homocedasticidade comprovada. A ausência da ordem experimental impede avaliar independência temporal por gráfico de sequência ou teste de autocorrelação. Essas limitações restringem a força das inferências dos testes.

## 6. Discussão e caracterização final

### Aplicação dos resultados

Os resultados podem orientar a descrição de padrões observados na coorte e a formulação de hipóteses para estudos posteriores sobre desempenho acadêmico e uso de GenAI. Em particular, a associação ajustada de estudo tradicional e uso de GenAI com Delta GPA merece investigação em um delineamento prospectivo. Os coeficientes deste estudo não devem ser usados para prever o efeito de intervir nas horas de estudo, no uso de GenAI ou na ansiedade, pois os fatores não foram randomizados e há possíveis variáveis de confusão.

Os resultados sustentam associação positiva entre os níveis altos de estudo tradicional e de uso de GenAI e a variação do GPA, após ajuste pelos blocos e pelos demais termos fatoriais. Não foi identificada evidência estatística de efeito principal de ansiedade nem das interações AB, AC, BC ou ABC ao nível de 5%. O resultado de AC é limítrofe, mas seu intervalo de confiança inclui zero e seu p-valor excede 0,05; não deve ser reportado como efeito confirmado.

A blocagem por caso de uso principal adicionou informação descritiva ao modelo: o erro residual foi menor e o R² foi maior do que no modelo sem blocos. Ainda assim, os blocos são categorias observadas, não blocos experimentais planejados. A distribuição desbalanceada — com 296 observações em Debugging/Troubleshooting e entre 62 e 71 nas demais categorias — impede interpretar essa diferença como validação de uma estratégia de randomização ou como garantia de controle de fontes de variação.

O delineamento observacional não satisfaz, por si só, o requisito de um experimento fatorial com pelo menos dez réplicas independentes por combinação. As 70 observações de cada célula são estudantes distintos na base, mas não foram produzidas por execuções independentes de tratamentos atribuídos pelo pesquisador. A ausência de aleatorização, de protocolo de execução e de sequência temporal registrada também limita a avaliação de independência. Consequentemente, os resultados caracterizam associações na população estudada e não devem ser generalizados como efeitos causais.

### Limitações e adequações necessárias

1. Os fatores são atributos observados e não foram manipulados; não há inferência causal.
2. `Primary_Use_Case` é um estrato natural e desbalanceado, não um bloco experimental planejado.
3. Há 70 registros por combinação, mas não há evidência de 70 réplicas experimentais independentes.
4. A normalidade dos resíduos foi rejeitada pelo teste de Shapiro–Wilk; o teste de Breusch–Pagan apresentou resultado limítrofe.
5. A ordem original de execução não está registrada. A sequência do CSV é apenas de processamento.
6. A versão e a referência primária da base devem ser confirmadas antes da entrega definitiva.
7. Este documento Markdown acompanha a versão LaTeX/PDF; a versão gerada deve ser conferida quanto às exigências formais finais da disciplina.

Para atender plenamente ao requisito de replicação experimental, um estudo futuro deverá definir um protocolo ético e viável, especificar unidades experimentais e fatores manipuláveis, planejar blocos antes da coleta, randomizar a ordem de execução e registrar cada unidade, tratamento, bloco, horário, resposta e eventual falha. Não se deve preencher retroativamente a ordem experimental com a ordem das linhas do CSV.

## 7. Conclusões e trabalhos futuros

Na análise com 70 observações por combinação, o modelo fatorial com cinco blocos naturais encontrou associação global entre os termos fatoriais e Delta GPA. Os efeitos ajustados de estudo tradicional e uso de GenAI foram positivos e significativos; os demais termos não atingiram significância de 5%. A inclusão dos blocos reduziu o MSE residual em 3,73% em relação ao modelo sem blocos, resultado descritivo e condicionado à amostra observacional.

Os diagnósticos apontaram não normalidade e possível heterogeneidade limítrofe, devendo os testes ser interpretados com cautela. Como não houve randomização, manipulação dos fatores ou registro da ordem de execução, as conclusões são associativas e não demonstram causalidade nem equivalem à conclusão de um experimento controlado com r=70 réplicas independentes.

Como trabalhos futuros, recomenda-se confirmar a proveniência da base, discutir com o docente a adequação do estudo observacional ao escopo da disciplina e, se necessário, planejar coleta experimental independente com blocos e ordem aleatorizada. O relatório também foi diagramado no modelo LaTeX/PDF do projeto e deve passar pela conferência final de submissão.

## 8. Matriz de atendimento ao escopo do projeto

| Critério | Atendimento nesta versão |
| --- | --- |
| Resumo, identificação do projeto e palavras-chave | Incluídos. |
| Contexto, problema, objetivo e hipótese | Apresentados na Introdução; a hipótese é explicitamente associativa. |
| AED anterior à análise dos resultados | Incluída em seção própria, com estatísticas e visualizações da coorte. |
| Resposta, fatores, níveis e combinações | Definidos; arranjo 2³ e médias das oito combinações apresentados. |
| Materiais, unidade observacional, métodos e ambiente | Fonte, estudante como unidade, definição dos fatores e modelo descritos. |
| Replicação independente e ordem aleatorizada | Não demonstradas nos dados; lacuna declarada, sem fabricar execução experimental. |
| Resultados com 70 observações por combinação | Apresentados exclusivamente para N=560; não há análise evolutiva de outros tamanhos. |
| Efeitos, interações, incerteza e significância | Efeitos ajustados, IC95%, p-valores e teste conjunto apresentados. |
| Blocagem e redução do erro | Modelo com cinco blocos comparado ao fatorial sem blocos; redução de MSE quantificada e interpretada com ressalvas. |
| Diagnósticos de resíduos | Gráficos e testes de normalidade e variância incluídos; limitações explicitadas. |
| Discussão, aplicação, conclusões e trabalhos futuros | Incluídos com distinção entre associação observada e inferência causal. |
| Formato final de submissão | Relatório Markdown e versão LaTeX/PDF gerados; conferência final conforme as exigências da disciplina ainda recomendada. |

## 9. Reprodução e arquivos de análise

Para regenerar especificamente os diagnósticos de resíduos do modelo bloqueado:

```bash
.venv/bin/python nova_entrega/gerar_diagnosticos_residuos_blocagem_r70.py
```

O script atualiza os gráficos de diagnóstico e `tabela_diagnosticos_residuos_blocagem_r70.csv`. Os dados analisados estão em `amostra_experimental_560_alunos.csv`; as tabelas de comparação de modelos e efeitos estão em `tabela_blocagem_modelos_r70.csv` e `tabela_blocagem_efeitos_r70.csv`. O arquivo `registro_residuos_analise_r70.csv` preserva os resíduos do modelo, a ordem de processamento e o campo de ordem experimental vazio, pois a fonte não contém essa informação.

O programa integrado do projeto está em `executar_experimento_completo.py`; antes de usá-lo para gerar novamente este documento, o gerador deve ser atualizado para reproduzir esta versão focada na blocagem e somente nos resultados r=70.

A versão LaTeX foi compilada em [PDF](docs/Relatorio_Latex/Relatorio_Final_Blocagem_r70.pdf), a partir da [fonte LaTeX](docs/Relatorio_Latex/main.tex), usando o padrão existente em `docs/Relatorio_Latex`.

## 10. Referências

- Ferreira, C. H. G. *Aula 4 — Descrição do Projeto*. Material da disciplina PCC170, 2026. [PDF](../Material%20Alunos%20DoE%202026-2/Aula%204%20-%20Descri%C3%A7%C3%A3o%20do%20Projeto.pdf).
- Ferreira, C. H. G. *Aula 7 — Projetos Fatoriais*. Material da disciplina PCC170, 2026. [PDF](../Material%20Alunos%20DoE%202026-2/Aula%207%20-%20Projetos%20Fatoriais.pdf).
- Jadon, L. *AI Impact on Students*. Kaggle. <https://www.kaggle.com/datasets/laveshjadon/ai-impact-on-students>.
