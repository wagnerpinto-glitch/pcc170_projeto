# Auditoria da base e da Entrega 2

## Escopo e reprodução

Esta auditoria compara a base CSV disponível no repositório, o recorte STEM + Junior e os números da apresentação entregue. A base não foi alterada.

- Base: [`../csv/ai_student_impact_dataset.csv`](../csv/ai_student_impact_dataset.csv)
- SHA-256: `4d911088c4b12d60a450a9acae6b606f4119ebbb48679518e427a4fc00778472`
- A cópia encontrada em `entrega2-com_notebooks_adaptados/entrega2-com_notebooks_adaptados/csv/` tem o mesmo SHA-256.
- Validação executada com o Python do ambiente `.venv`; os valores abaixo podem ser reproduzidos lendo o CSV, filtrando `Major_Category == "STEM"` e `Year_of_Study == "Junior"`, definindo `Delta_GPA = Post_Semester_GPA - Pre_Semester_GPA`, e aplicando as regras de fatores descritas adiante.

## Integridade verificada

| Verificação | Resultado |
|---|---:|
| Registros e colunas | 50.000 × 16 |
| Valores ausentes na base | 0 |
| `Student_ID` duplicado | 0 |
| Faixa de `Student_ID` | 100001–150000 |
| GPA pré | 1,183–3,998; média 3,146; DP 0,479 |
| GPA pós | 1,000–4,000; média 3,349; DP 0,496 |
| Ansiedade | 1–10 |
| Horas de estudo tradicional | 1,00–35,86 |
| Observações STEM + Junior | 3.279 |
| Uso passivo pela definição da Entrega 2 | 813/3.279 (24,79% do recorte) |
| GPA pós no teto 4,0 no recorte | 396/3.279 (12,08%) |

Não houve valores fora das faixas verificadas para GPA, ansiedade e horas. Identificador único e ausência de nulos não demonstram que os registros sejam amostra probabilística ou independentes.

## Recálculo das oito células

Definições operacionais da Entrega 2: `A=+1` para `Copywriting/Drafting` ou `Direct_Answer_Generation`, `A=-1` caso contrário; `B=+1` para ansiedade `> 4`, `B=-1` para `≤ 4`; `C=+1` para horas `> 10,91`, `C=-1` para `≤ 10,91`. A ordem abaixo é a de Yates.

| Yates | n CSV | Média ΔGPA CSV | DP amostral CSV | n no slide entregue | Média no slide entregue |
|---|---:|---:|---:|---:|---:|
| (1) | 667 | 0,196316 | 0,171876 | 442 | −0,021 |
| a | 210 | 0,152010 | 0,197887 | 225 | −0,089 |
| b | 576 | 0,200533 | 0,184495 | 382 | −0,029 |
| ab | 187 | 0,091487 | 0,235723 | 181 | −0,134 |
| c | 639 | 0,317008 | 0,169757 | 667 | +0,104 |
| ac | 235 | 0,252272 | 0,176036 | 371 | +0,024 |
| bc | 584 | 0,323104 | 0,172877 | 614 | +0,088 |
| abc | 181 | 0,232536 | 0,178912 | 397 | +0,028 |
| **Total** | **3.279** |  |  | **3.279** |  |

Os números do CSV coincidem, após arredondamento, com `entrega2/dados/quadro_combinacoes.csv`, a tabela revisada do projeto e a fonte LaTeX atual da apresentação revisada. Não coincidem com a tabela da apresentação entregue. Embora ambos os quadros somem 3.279 registros, as contagens e médias de todas as células diferem; não é uma diferença de arredondamento.

## Rastreabilidade e limites da conclusão

- Não há um segundo conteúdo de CSV entre as duas cópias locais: os hashes são idênticos.
- O PDF entregue está em uma pasta não rastreada pelo Git e não foi localizado um fonte/versionamento da apresentação entregue que permita reproduzir aquela tabela. As fontes e CSVs revisados disponíveis usam os valores recalculados acima.
- A auditoria não encontrou evidência suficiente para determinar se a tabela entregue veio de uma versão anterior do conjunto, outra regra de classificação/corte, estado de notebook diferente ou erro de geração/edição. Portanto, **a origem da discrepância continua indeterminada**; não atribuir causa sem documentação adicional.
- Há inconsistência entre descrições anteriores que chamam os dados de “reais” e a possibilidade de serem sintéticos. A página pública do Kaggle confirma o título e a descrição de uma base com 50.000 registros, mas não basta para verificar o processo de geração, a população representada ou a independência dos registros. No relatório, identificar a fonte e declarar a proveniência/natureza como não verificada até haver documentação primária.
- O limite superior observado de GPA pós em 4,0 é compatível com efeito de teto, mas, sozinho, não demonstra que o teto cause os padrões dos resíduos ou os efeitos calculados.

## Consequências para a análise final

1. Recalcular todos os resultados a partir do CSV cujo hash está registrado; não copiar as estatísticas discordantes do slide entregue.
2. Descrever o recorte, os cortes e as categorias de uso passivo de forma explícita e testar definições alternativas como sensibilidade.
3. Tratar os fatores da Entrega 2 como características observacionais e os resultados como associações, sem alegar causalidade ou que o pareamento cria replicações experimentais independentes.
4. Investigar variância por célula, resíduos, teto de GPA, decomposição da soma de quadrados e influência, sem inferir a causa a partir de um teste ou de uma célula isolada.
