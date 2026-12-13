# Relatorio de Blocagem, Estabilidade e Decisao — r = 70

## Objetivo

Avaliar o arranjo fatorial `A x B x C` usando blocagem por **Caso de Uso da IA**. Cada um dos cinco casos de uso e um bloco completo: todos contem as oito celulas do arranjo `2^3`.

Os efeitos fatoriais sao interpretados em unidades de `GPA_Delta`; em codificacao `-1/+1`, o efeito e `2 x beta`.

## Comparacao dos modelos

| Modelo | R2 | R2 ajustado | SSE | MS erro |
|---|---:|---:|---:|---:|
| Fatorial sem bloco | 13,97% | 12,88% | 86,03% | 0,031574 |
| Fatorial com 5 blocos | 17,78% | 16,13% | 82,22% | 0,030396 |
| Blocos + 4 covariaveis | 27,16% | 25,15% | 72,84% | 0,027126 |

A blocagem por caso de uso reduz o erro experimental e o modelo ajustado com as quatro covariaveis produz a menor SSE e o menor MSE.

As covariaveis sao:

- `Pre_Semester_GPA`
- `Skill_Retention_Score`
- `Tool_Diversity`
- `Perceived_AI_Dependency`

## Achados ajustados

No modelo completo com blocos e covariaveis:

- **A — Estudo tradicional:** efeito `+0,110366`, IC90 `[+0,086924; +0,133808]`, `p < 0,0001`.
- **B — Uso de GenAI:** efeito `+0,062575`, IC90 `[+0,036296; +0,088853]`, `p = 9,85 x 10^-5`.
- **AC — Estudo x Ansiedade:** efeito `-0,031431`, IC90 `[-0,054484; -0,008377]`, `p = 0,0251`.
- **AB, C, BC e ABC:** nao foram estatisticamente sustentados no ajuste completo.

Os resultados confirmam o achado central do projeto: o estudo tradicional tem o efeito mais consistente. O uso de GenAI tambem permanece positivo e significativo depois do ajuste por bloco e covariaveis.

## Estabilidade leave-one-block-out

Ao retirar cada caso de uso, o efeito de A permaneceu positivo em todas as cinco reanalises:

- efeito minimo: `+0,099441`;
- efeito maximo: `+0,111796`;
- todos os IC90 inferiores ficaram acima de zero.

Portanto, o efeito principal de A e robusto a remocao de qualquer bloco.

## Decisao

Com base no criterio de sinal, significancia e estabilidade:

1. **Apoiar** o efeito positivo do estudo tradicional sobre `GPA_Delta`.
2. **Manter** o uso de GenAI como fator principal positivo, embora menor.
3. **Considerar** a interacao AC em propostas de intervencao para estudantes com diferentes niveis de ansiedade.
4. **Nao priorizar** os efeitos AB, BC e ABC com base na evidencia ajustada atual.

## Limite interpretativo

Os blocos sao estratos naturais observacionais — casos de uso — e nao blocos de alocacao aleatoria criada pela execucao do experimento. A conclusao controla variacao entre casos de uso, mas nao substitui inferencia causal de um projeto com aleatorizacao e medidas repetidas dentro da mesma unidade.

## Arquivos

- Script: [executar_blocagem_estabilidade_decisao_r70.py](executar_blocagem_estabilidade_decisao_r70.py)
- Comparacao dos modelos: [tabela_blocagem_modelos_r70.csv](tabela_blocagem_modelos_r70.csv)
- Efeitos ajustados: [tabela_blocagem_efeitos_r70.csv](tabela_blocagem_efeitos_r70.csv)
- Sensibilidade leave-one-block-out: [tabela_blocagem_leave_one_block_out_r70.csv](tabela_blocagem_leave_one_block_out_r70.csv)
- Decisao: [tabela_blocagem_decisao_r70.csv](tabela_blocagem_decisao_r70.csv)

## Graficos complementares

Os seguintes graficos sintetizam os resultados ajustados e a estabilidade da blocagem:

1. [89_blocagem_floresta_efeitos_ajustados_r70.png](figures/89_blocagem_floresta_efeitos_ajustados_r70.png) — floresta dos efeitos fatoriais com IC90.
2. [90_blocagem_heatmap_bloco_tratamento_r70.png](figures/90_blocagem_heatmap_bloco_tratamento_r70.png) — medias dos oito tratamentos em cada caso de uso.
3. [91_blocagem_covariaveis_ic90_r70.png](figures/91_blocagem_covariaveis_ic90_r70.png) — coeficientes das quatro covariaveis no modelo completo.
4. [92_blocagem_sensibilidade_achados_r70.png](figures/92_blocagem_sensibilidade_achados_r70.png) — sensibilidade dos efeitos A, B e AC ao retirar um bloco.
5. [93_blocagem_interacao_A_C_marginal_r70.png](figures/93_blocagem_interacao_A_C_marginal_r70.png) — desempenho marginal ajustado de A em cada nivel de ansiedade.

