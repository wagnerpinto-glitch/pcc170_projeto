# Análise exploratória: modo principal de uso de IA em STEM/Junior

## 1. Qual coluna representa o modo de uso?

A coluna mais próxima desse conceito no [CSV original](../csv/ai_student_impact_dataset.csv) é **`Primary_Use_Case`**, isto é, a categoria de uso principal de IA registrada para o aluno. Ela é uma variável **categórica nominal**: suas categorias não têm ordenação natural. Os nomes abaixo são traduções interpretativas dos rótulos, não definições operacionais oficiais:

| Categoria original | Tradução aproximada |
|---|---|
| `Debugging/Troubleshooting` | Depuração e solução de problemas |
| `Direct_Answer_Generation` | Geração direta de respostas |
| `Copywriting/Drafting` | Redação e elaboração de textos |
| `Ideation` | Geração de ideias |
| `Summarizing_Reading` | Resumo e leitura |

O nome da coluna sugere um **uso principal**, não prova que o estudante use a IA exclusivamente dessa maneira, nem informa quanto tempo dedicou a cada atividade. Não localizamos no CSV um dicionário que defina como essa categoria foi coletada ou gerada.

## 2. Recorte e frequências

Foram selecionadas as linhas com `Major_Category = STEM` e `Year_of_Study = Junior`: **3.279 alunos**, com identificadores distintos e sem valores ausentes nas variáveis usadas nesta análise. Percentuais usam 3.279 como denominador.

| Modo principal | Alunos | Percentual |
|---|---:|---:|
| Depuração e solução de problemas | 1.684 | 51,36% |
| Geração direta de respostas | 412 | 12,56% |
| Redação e elaboração de textos | 401 | 12,23% |
| Geração de ideias | 399 | 12,17% |
| Resumo e leitura | 383 | 11,68% |
| **Total** | **3.279** | **100,00%** |

A **moda** da variável categórica é depuração e solução de problemas. Não faz sentido calcular média ou mediana dos nomes das categorias. O valor de 51,36% refere-se ao recorte STEM/Junior, não a todos os alunos STEM.

## 3. Indicadores descritivos por categoria

Como contexto, a tabela compara variáveis numéricas **dentro de cada modo de uso**. ΔGPA é GPA pós-semestre menos GPA pré-semestre; DP é o desvio-padrão amostral. Retenção usa a escala 0–100 registrada em `Skill_Retention_Score`.

| Modo principal | ΔGPA médio | DP ΔGPA | Mediana ΔGPA | ΔGPA negativo | Horas GenAI/semana: média / mediana | Retenção média |
|---|---:|---:|---:|---:|---:|---:|
| Depuração e solução de problemas | +0,2734 | 0,1924 | +0,2640 | 7,07% | 10,37 / 7,23 | 77,69 |
| Geração direta de respostas | +0,1490 | 0,2344 | +0,1925 | 22,57% | 10,30 / 7,68 | 72,81 |
| Redação e elaboração de textos | +0,2220 | 0,1674 | +0,2230 | 9,48% | 10,79 / 8,08 | 74,31 |
| Geração de ideias | +0,2380 | 0,1615 | +0,2310 | 7,02% | 10,52 / 7,87 | 75,40 |
| Resumo e leitura | +0,2148 | 0,1639 | +0,2150 | 9,40% | 10,26 / 6,94 | 73,11 |

No conjunto STEM/Junior, o ΔGPA médio é **+0,2404**, a mediana é +0,2400 e o DP é 0,1932. As horas de GenAI têm média 10,42 e mediana 7,46 por semana; a diferença entre média e mediana recomenda não resumir a intensidade de uso apenas pela média.

### O que os dados sugerem?

- Depuração é o modo mais frequente e apresenta, neste arquivo, maior ΔGPA médio e maior retenção média entre as cinco categorias.
- Geração direta de respostas apresenta menor ΔGPA médio e maior proporção de ΔGPA negativo. Sua mediana de +0,1925 é maior que sua média de +0,1490; o DP também é o maior dos cinco, indicando dispersão relevante. Isso **não identifica a causa** dessas diferenças.
- Os grupos não têm necessariamente condições iniciais iguais. Por exemplo, o GPA pré médio é 3,1856 na geração direta e 3,1443 na depuração; o teto de GPA pós em 4,0 ocorre em 8,98% e 14,49% dos respectivos grupos. Comparar apenas ΔGPA sem considerar o GPA inicial pode induzir interpretações equivocadas.
- Existem **dois registros com zero horas semanais de GenAI** que ainda possuem um modo principal informado: um em depuração e um em redação. Isso pode refletir arredondamento, período de referência ou inconsistência; a base isoladamente não permite decidir.

## 4. É possível classificar como “ativo” e “passivo”?

O [notebook e análise anterior](../ANALISE_ENTREGA01_DADOS_E_CODIGO.md) utilizaram uma recodificação **definida pelo pesquisador**: `Copywriting/Drafting` e `Direct_Answer_Generation` como “passivo”; os outros três como “ativo”. No presente recorte, isso produz **813 alunos (24,79%)** no primeiro grupo e **2.466 (75,21%)** no segundo.

Essa divisão **não é um campo original nem uma classificação validada**. Por exemplo, redigir ou resumir pode envolver participação ativa ou mera cópia, dependendo de como a ferramenta é usada; o rótulo principal não mede essa participação. Para uma análise inicial, é mais transparente manter as cinco categorias. Se for necessário um fator binário em um novo planejamento, a regra deve ser justificada antes da análise, com teste de sensibilidade e relato das categorias agrupadas.

Esta variável não é um dos fatores A, B ou C das análises anteriores de estudo tradicional, horas de GenAI e ansiedade. Incluí-la como fator exige definir novamente o desenho e verificar os tamanhos das células.

## 5. Limitações e reprodução

Os registros são analisados como **dados observacionais**: diferenças entre categorias são associações descritivas, não evidência de que uma forma de uso cause ganho ou perda de GPA. Também não se pode generalizar para estudantes reais sem confirmar origem, método de geração/coleta e representatividade do conjunto. Comparações futuras podem avaliar GPA inicial, horas de estudo e intensidade de uso, sem pressupor que ajuste estatístico resolva todos os confundimentos.

A [tabela CSV](tabela_modo_uso_ia_stem_junior.csv) contém as contagens e estatísticas adicionais, incluindo quartis, GPA pré/pós e frequência do teto. Para reproduzi-la a partir da raiz:

```bash
.venv/bin/python nova_entrega/analisar_modo_uso_stem_junior.py
```

O [script](analisar_modo_uso_stem_junior.py) interrompe a execução se faltarem dados necessários ou se houver IDs duplicados no recorte.
