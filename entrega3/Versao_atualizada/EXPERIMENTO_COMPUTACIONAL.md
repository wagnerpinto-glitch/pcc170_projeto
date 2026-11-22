# Experimento computacional fatorial 2³

## Pergunta e fatores

Pergunta preditiva: quanto o algoritmo e a disponibilidade das variáveis de uso de IA e de ansiedade/estudo alteram o erro de predição de ΔGPA na coorte STEM + Junior? O experimento mede desempenho preditivo nesta base, não efeito causal da IA.

| Fator | −1 | +1 |
|---|---|---|
| Aᶜ: algoritmo | Ridge | Random Forest Regressor |
| Bᶜ: dados de IA | sem `Primary_Use_Case` | com `Primary_Use_Case`, em categorias nominais |
| Cᶜ: contexto | sem ansiedade e estudo | com ansiedade e horas de estudo |

`Pre_Semester_GPA` é preditor comum. `Post_Semester_GPA` e `Delta_GPA` não são preditores. A resposta é ΔGPA = GPA pós − GPA pré. A disponibilidade temporal das variáveis de IA, ansiedade e estudo é desconhecida; os resultados não garantem previsão no início do semestre.

## Protocolo executado

- Coorte: 3.279 estudantes STEM + Junior. Uma partição aleatória de 328 estudantes foi reservada para o teste final; os 2.951 restantes formaram o desenvolvimento.
- O desenvolvimento foi dividido aleatoriamente em dez blocos mutuamente disjuntos, com 295 ou 296 estudantes. Cada bloco teve divisão treino/validação de 80/20: 236 no treino e 59 ou 60 na validação. As oito configurações de um bloco usaram exatamente as mesmas partições.
- Foram feitos 80 ajustes completos, em ordem de execução aleatória. Todos os 3.279 IDs aparecem uma única vez na tabela de partições; treino, validação, blocos e teste final não se sobrepõem. A alocação dos blocos não usa ΔGPA.
- As cinco categorias de `Primary_Use_Case` aparecem em todos os conjuntos de treino; a validação do bloco 10 não contém `Summarizing_Reading`. As contagens por partição foram exportadas para permitir avaliar essa cobertura desigual. O codificador one-hot também está configurado para tolerar categorias novas na validação.
- Ridge: `alpha=1`; `StandardScaler` ajustado apenas no treino para preditores numéricos. Random Forest: 300 árvores, `max_depth=None`, `min_samples_leaf=5`, `max_features=1.0`, bootstrap e `n_jobs=1`; preditores numéricos sem escalonamento. `Primary_Use_Case` é codificada por one-hot, ajustada no treino, com `handle_unknown="ignore"`. Não houve imputação ou busca de hiperparâmetros.
- Métrica principal: RMSE em pontos de ΔGPA. Secundárias: MAE, viés (previsto − observado) e R².
- Contrastes fatoriais: calculados dentro de cada bloco e comparados entre dez blocos por IC t com 9 g.l.; p-valores bicaudais ajustados por Holm para os sete efeitos.
- Seleção pré-fixada com o usuário: menor RMSE médio; diferenças de até 0,01 ponto do mínimo são empate prático. Entre configurações empatadas, priorizar Ridge, depois menos famílias opcionais de preditores e, persistindo empate, o menor RMSE médio.
- A aprovação do protocolo pelo professor foi informada pelo usuário. Blocos disjuntos não provam independência estatística nem amostragem de dez populações independentes.

## Desempenho de validação

RMSE médio e desvio-padrão entre os dez blocos, em pontos de ΔGPA:

| Configuração | RMSE médio ± DP |
|---|---:|
| Random Forest; IA +; contexto + | 0,1755 ± 0,0146 |
| Ridge; IA +; contexto + | 0,1759 ± 0,0094 |
| Ridge; IA −; contexto + | **0,1779 ± 0,0154** |
| Random Forest; IA −; contexto + | 0,1801 ± 0,0179 |
| Random Forest; IA +; contexto − | 0,1883 ± 0,0150 |
| Ridge; IA +; contexto − | 0,1891 ± 0,0125 |
| Ridge; IA −; contexto − | 0,1898 ± 0,0150 |
| Random Forest; IA −; contexto − | 0,1922 ± 0,0213 |

O menor RMSE médio observado foi 0,1755 (Random Forest com IA e contexto). A regra de empate colocou quatro configurações dentro de 0,01 ponto do mínimo; foi selecionado Ridge sem `Primary_Use_Case`, com ansiedade e estudo, por ser Ridge e usar menos famílias opcionais. Seu RMSE médio foi 0,1779, 0,0025 acima do mínimo.

### Contrastes pareados no RMSE

Efeitos negativos representam redução média do RMSE no nível +1 em comparação ao nível −1; são médias fatoriais sobre os demais fatores e os blocos.

| Efeito | Contraste médio | IC t 95% (gl=9) | p Holm |
|---|---:|---:|---:|
| Aᶜ: Random Forest − Ridge | +0,0008 | [−0,0046; 0,0062] | 1,000 |
| Bᶜ: IA disponível − sem IA | −0,0028 | [−0,0073; 0,0018] | 0,989 |
| Cᶜ: ansiedade/estudo − sem contexto | **−0,0125** | **[−0,0186; −0,0064]** | **0,0087** |
| AᶜBᶜ | −0,0015 | [−0,0032; 0,0003] | 0,536 |
| AᶜCᶜ | +0,0000 | [−0,0019; 0,0019] | 1,000 |
| BᶜCᶜ | −0,0005 | [−0,0017; 0,0007] | 1,000 |
| AᶜBᶜCᶜ | +0,0001 | [−0,0012; 0,0014] | 1,000 |

Com esta divisão e estes hiperparâmetros, a disponibilidade conjunta de ansiedade e horas de estudo reduziu o RMSE médio, após o ajuste de Holm. Não houve evidência de redução média pelo algoritmo Random Forest ou pela inclusão de `Primary_Use_Case`; isso não demonstra igualdade nem ausência de utilidade em outros dados ou configurações. A inferência usa apenas dez contrastes por efeito e depende das premissas do teste t pareado.

## Avaliação final reservada

Depois da seleção, a configuração escolhida foi ajustada em todo o conjunto de desenvolvimento (n=2.951) e avaliada uma vez no teste reservado (n=328):

| Métrica | Estimativa | IC bootstrap 95% |
|---|---:|---:|
| RMSE | 0,1715 | [0,1567; 0,1860] |
| MAE | 0,1343 | [0,1230; 0,1457] |
| Viés (previsto − observado) | +0,0014 | [−0,0166; 0,0194] |
| R² | 0,1452 | — |

Os ICs bootstrap são condicionais ao modelo ajustado e ao teste reservado; não incluem a incerteza de seleção, variação entre amostras de treino ou incerteza de validação externa. Embora a partição final tenha sido reservada antes da seleção deste experimento, a base e ΔGPA já haviam sido examinados nas entregas anteriores. Portanto, este resultado é uma avaliação interna, não uma validação independente ou externa.

## Diagnósticos do modelo de RMSE

O modelo aditivo `RMSE ~ bloco + Aᶜ*Bᶜ*Cᶜ` tem 80 respostas, 63 g.l. residuais e R²=0,835. Nos resíduos, Shapiro–Wilk W=0,986, p=0,543; Brown–Forsythe F=0,313, p=0,946; assimetria=−0,171 e curtose em excesso=−0,120. O limiar exploratório de Cook 4/80 foi excedido por oito pontos. Esses testes e limiares têm pouca informação com dez blocos e não comprovam que as premissas são verdadeiras. Os resíduos incluem variação bloco×configuração e erro, não constituindo uma estimativa de erro puro.

## Arquivos gerados e reprodução

O script [experimento_computacional.py](./experimento_computacional.py) gera:

- Manifestos e auditoria das divisões: [manifesto_blocos.csv](./experimento_computacional/dados/manifesto_blocos.csv), [manifesto_execucoes.csv](./experimento_computacional/dados/manifesto_execucoes.csv), [divisao_estudantes.csv](./experimento_computacional/dados/divisao_estudantes.csv) e [contagens_categoria_por_particao.csv](./experimento_computacional/dados/contagens_categoria_por_particao.csv).
- Métricas e inferência: [resultados_por_execucao.csv](./experimento_computacional/dados/resultados_por_execucao.csv), [resumo_configuracoes.csv](./experimento_computacional/dados/resumo_configuracoes.csv), [contrastes_fatoriais.csv](./experimento_computacional/dados/contrastes_fatoriais.csv), [contrastes_por_bloco.csv](./experimento_computacional/dados/contrastes_por_bloco.csv), [selecao_configuracao.csv](./experimento_computacional/dados/selecao_configuracao.csv) e [diagnosticos_modelo_rmse.csv](./experimento_computacional/dados/diagnosticos_modelo_rmse.csv).
- Predições: [predicoes_validacao.csv](./experimento_computacional/dados/predicoes_validacao.csv), [predicoes_teste_final.csv](./experimento_computacional/dados/predicoes_teste_final.csv) e [avaliacao_teste_final.csv](./experimento_computacional/dados/avaliacao_teste_final.csv).
- Figuras: [RMSE e diagnóstico](./experimento_computacional/figuras/01_rmse_por_configuracao_e_diagnostico.png), [contrastes pareados](./experimento_computacional/figuras/02_contrastes_rmse.png), [teste final](./experimento_computacional/figuras/03_teste_final.png) e [resíduos do modelo de RMSE](./experimento_computacional/figuras/04_distribuicao_residuos_rmse.png).

Reexecução a partir da raiz do repositório: `.venv/bin/python entrega3/experimento_computacional.py`. As métricas e predições são determinísticas para as versões e sementes registradas; durações de ajuste e timestamp do manifesto variam entre execuções.
