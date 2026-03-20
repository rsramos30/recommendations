# Quickstart Validation

Este documento define um caminho curto para validar o workbench antes de expandir o escopo.

## Meta do quickstart

Em até uma primeira rodada de implementação, o repositório deve conseguir:

1. carregar uma amostra pequena de dataset
2. converter para o formato canônico
3. gerar split cronológico
4. treinar um baseline simples
5. calcular Recall@10 e NDCG@10
6. exportar uma tabela Markdown com os resultados

## Cenário 1 — Ingestão mínima

### Passos
- carregar subset pequeno de H&M ou Instacart
- executar parser
- validar arquivos canônicos

### Esperado
- arquivos canônicos persistidos em `data/canonical/...`
- logs sem erro crítico

## Cenário 2 — Split cronológico

### Passos
- gerar split com seed fixa
- reexecutar com a mesma seed

### Esperado
- partições idênticas
- metadados do split persistidos

## Cenário 3 — Baseline smoke

### Passos
- treinar Popularity ou ItemKNN numa amostra
- inferir top-K no conjunto de teste

### Esperado
- artefato de métricas salvo
- sumário Markdown salvo

## Cenário 4 — Export para paper

### Passos
- transformar métricas em tabela Markdown
- gerar uma figura simples de comparação

### Esperado
- tabela em `outputs/tables/`
- figura em `outputs/figures/`
- resumo em `outputs/summaries/`

## Critério de aprovação do quickstart

Se os 4 cenários rodarem com sucesso, o workbench está pronto para implementação dos baselines completos e do CTMBR.

