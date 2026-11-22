# Apresentação revisada da Entrega 2

Fonte: `apresentacao.tex`; PDF: `apresentacao.pdf`. Tema Beamer Madrid, paleta azul. A versão anterior não foi alterada.

As tabelas, os números do modelo e os gráficos de interação e distribuições são gerados por `gerar_tabelas.py` a partir dos CSVs em `../../dados/`, produzidos pelo script principal. O mesmo script copia as demais figuras revisadas de `../../figuras/`. Se a análise for reexecutada, gere novamente as tabelas e as figuras e revise também as afirmações narrativas.

```bash
cd apresentacao/entrega02_revisada
MPLBACKEND=Agg python gerar_tabelas.py
latexmk -pdf -interaction=nonstopmode -halt-on-error apresentacao.tex
```

O script principal grava em `dados/` e `figuras/` relativos ao diretório corrente; execute-o em uma cópia isolada para evitar sobrescrever trabalho existente. As informações de reprodução e as ressalvas estatísticas estão em [RESULTADOS_ENTREGA02.md](../../RESULTADOS_ENTREGA02.md).

O [relatório revisado](../../relatorio/relatorio_entrega02_revisado.tex) compartilha as tabelas e figuras desta pasta. Após gerar os arquivos acima, compile-o a partir de `../../relatorio/` com `pdflatex relatorio_entrega02_revisado.tex` duas vezes.
