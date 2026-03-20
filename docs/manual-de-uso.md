# Manual de Uso

## 1. Visao geral

Este projeto e um workbench de pesquisa para recomendacao de proxima cesta.
O fluxo principal e:

1. ler um dataset bruto
2. converter para formato canonico
3. gerar split cronologico
4. treinar um modelo
5. avaliar o ranking
6. exportar tabelas, figuras e sumarios para o paper

O ponto de entrada e a CLI `ctmbr`, definida em [src/ctmbr/cli.py](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/src/ctmbr/cli.py).

## 2. Estrutura do projeto

- [configs](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/configs): arquivos YAML de datasets, modelos e experimentos.
- [data/raw](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/data/raw): dados brutos.
- [data/canonical](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/data/canonical): datasets convertidos para o formato interno.
- [data/splits](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/data/splits): splits cronologicos persistidos.
- [src/ctmbr/data](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/src/ctmbr/data): ingestao, validacao e split.
- [src/ctmbr/baselines](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/src/ctmbr/baselines): baselines.
- [src/ctmbr/models](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/src/ctmbr/models): modelo CTMBR.
- [src/ctmbr/training](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/src/ctmbr/training): orquestracao de treino e avaliacao.
- [src/ctmbr/export](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/src/ctmbr/export): export dos artefatos do paper.
- [outputs](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/outputs): runs, tabelas, figuras e sumarios gerados.
- [paper](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/paper): copia dos artefatos para uso direto no manuscrito.

## 3. Instalacao

No PowerShell:

```powershell
cd C:\Users\Rodrigo\recomendacoes\ctmbr-article-spec-kit
python -m pip install -e .[dev]
```

Para ver os comandos:

```powershell
ctmbr --help
```

## 4. Como o sistema funciona

### 4.1 Preparacao de dados

O comando `prepare-data`:

- le um YAML em [configs/datasets](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/configs/datasets)
- escolhe o parser correto
- converte os dados brutos para o formato canonico
- valida o contrato do dataset
- grava Parquet e `dataset_manifest.json`

Implementacao principal:
- [pipeline.py](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/src/ctmbr/data/pipeline.py)
- [parsers.py](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/src/ctmbr/data/parsers.py)
- [validators.py](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/src/ctmbr/data/validators.py)

Arquivos canonicos gerados por dataset:

- `users.parquet`
- `items.parquet`
- `baskets.parquet`
- `basket_items.parquet`
- `dataset_manifest.json`

### 4.2 Split cronologico

O split e gerado por usuario e sempre respeita a ordem temporal:

- se o usuario tiver 1 cesta: tudo vira treino
- se tiver 2 cestas: primeira treino, segunda teste
- se tiver 3 ou mais: ultimas duas viram validacao e teste

Implementacao:
- [splits.py](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/src/ctmbr/data/splits.py)

Arquivos gerados:

- `basket_partitions.parquet`
- `queries.parquet`
- `split_manifest.json`

### 4.3 Treino e avaliacao

O comando `train` executa o pipeline de ponta a ponta:

1. garante que o dataset canonico existe
2. garante que o split existe
3. monta o contexto de treino
4. cria o recomendador a partir do YAML do modelo
5. treina o modelo
6. gera rankings para `valid` e `test`
7. calcula metricas
8. salva artefatos do run

Implementacao:
- [runner.py](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/src/ctmbr/training/runner.py)
- [context.py](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/src/ctmbr/training/context.py)
- [factory.py](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/src/ctmbr/baselines/factory.py)

Metricas calculadas:

- Recall@K
- NDCG@K
- catalog coverage
- long-tail recall
- calibration error

Implementacao:
- [metrics.py](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/src/ctmbr/evaluation/metrics.py)
- [pipeline.py](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/src/ctmbr/evaluation/pipeline.py)

### 4.4 Export para paper

O comando `export-paper`:

- le todos os runs concluidos em [outputs/runs](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/outputs/runs)
- agrega as metricas
- gera a tabela principal
- gera a tabela de ablacao quando houver variantes CTMBR suficientes
- gera figura comparativa
- copia os artefatos para [paper/tables](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/paper/tables) e [paper/figures](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/paper/figures)

Implementacao:
- [paper.py](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/src/ctmbr/export/paper.py)

## 5. Modelos disponiveis

Os YAMLs ficam em [configs/models](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/configs/models).

Baselines:

- `popularity`
- `itemknn`
- `bprmf`
- `lightgcn`
- `gru4rec`

Variantes CTMBR:

- `ctmbr_full`
- `ctmbr_no_temporal`
- `ctmbr_no_multimodal`
- `ctmbr_no_causal`

## 6. Como o CTMBR funciona nesta v1

Implementacao:
- [ctmbr.py](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/src/ctmbr/models/ctmbr.py)

O score final mistura quatro sinais:

- `stable`: preferencia estavel do usuario com base nos itens ja consumidos
- `structural`: similaridade por coocorrencia em cestas
- `temporal`: reforco dos itens recentes com decaimento
- `multimodal`: similaridade semantica por texto e metadados

Depois disso, o modelo aplica:

- `causal`: ajuste por propensao inversa simples baseada em popularidade
- `popularity`: termo pequeno de estabilizacao

Em termos praticos, o CTMBR desta v1 nao e uma GNN completa nem um modelo causal forte. Ele e um modelo hibrido reproduzivel, modular e abladivel, adequado para validar o pipeline do artigo e gerar artefatos iniciais.

## 7. Comandos principais

### 7.1 Preparar dataset

```powershell
ctmbr prepare-data --dataset hm_sample
ctmbr prepare-data --dataset instacart_sample
```

### 7.2 Treinar um baseline

```powershell
ctmbr train --dataset hm_sample --model popularity
ctmbr train --dataset hm_sample --model itemknn
ctmbr train --dataset hm_sample --model bprmf
ctmbr train --dataset hm_sample --model lightgcn
ctmbr train --dataset hm_sample --model gru4rec
```

### 7.3 Treinar CTMBR

```powershell
ctmbr train --dataset hm_sample --model ctmbr_full
ctmbr train --dataset hm_sample --model ctmbr_no_temporal
ctmbr train --dataset hm_sample --model ctmbr_no_multimodal
ctmbr train --dataset hm_sample --model ctmbr_no_causal
```

### 7.4 Reavaliar um run existente

```powershell
ctmbr evaluate --run-dir outputs\runs\<run_id>
```

### 7.5 Exportar material para o paper

```powershell
ctmbr export-paper --dataset hm_sample
```

## 8. Ordem recomendada de uso

Para um ciclo completo:

```powershell
python -m pip install -e .[dev]

ctmbr prepare-data --dataset hm_sample
ctmbr train --dataset hm_sample --model popularity
ctmbr train --dataset hm_sample --model itemknn
ctmbr train --dataset hm_sample --model bprmf
ctmbr train --dataset hm_sample --model lightgcn
ctmbr train --dataset hm_sample --model gru4rec
ctmbr train --dataset hm_sample --model ctmbr_full
ctmbr train --dataset hm_sample --model ctmbr_no_temporal
ctmbr train --dataset hm_sample --model ctmbr_no_multimodal
ctmbr train --dataset hm_sample --model ctmbr_no_causal
ctmbr export-paper --dataset hm_sample
pytest
```

## 9. O que sai em cada run

Cada run gera uma pasta em [outputs/runs](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/outputs/runs):

- `config.yaml`: configuracao congelada do run
- `metadata.json`: identificacao, seed, split e status
- `metrics.json`: metricas primarias, secundarias e por particao
- `metrics.csv`: versao tabular das metricas
- `training_curves.json`: curvas ou metadados de treino
- `summary.md`: resumo textual do run
- `predictions_valid.parquet`
- `predictions_test.parquet`
- `tables/main_benchmark.csv`
- `tables/main_benchmark.md`
- `figures/benchmark.png`
- `explanations/` para CTMBR

## 10. Como ler os resultados

### 10.1 Arquivo principal do run

Abra primeiro:

- [metrics.json](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/outputs/runs/20260320T170045Z-hm_sample-ctmbr_full-d946ddb6/metrics.json)

Campos:

- `primary_metrics`: metricas principais do benchmark
- `secondary_metrics`: cobertura, long tail e calibracao
- `slice_metrics`: metricas por particao, tipicamente `valid` e `test`

### 10.2 Tabela agregada

Depois veja:

- [main_benchmark.csv](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/outputs/tables/main_benchmark.csv)
- [ablation.csv](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/outputs/tables/ablation.csv)

### 10.3 Explicabilidade

Nos runs CTMBR, abra a pasta `explanations/`.
Cada previsao explicada inclui:

- componentes do score
- itens de suporte mais influentes
- um contrafactual minimo removendo um item do historico

## 11. Como adicionar um novo dataset

Passos:

1. criar a pasta do dataset em [data/raw](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/data/raw)
2. criar um YAML em [configs/datasets](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/configs/datasets)
3. implementar o parser em [parsers.py](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/src/ctmbr/data/parsers.py)
4. registrar o parser em [pipeline.py](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/src/ctmbr/data/pipeline.py)
5. rodar `ctmbr prepare-data --dataset <nome>`

O parser novo precisa produzir:

- usuarios
- itens
- cestas
- relacao cesta-item
- manifest

## 12. Como adicionar um novo modelo

Passos:

1. implementar a classe em [src/ctmbr/baselines](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/src/ctmbr/baselines) ou [src/ctmbr/models](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/src/ctmbr/models)
2. registrar a fabrica em [factory.py](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/src/ctmbr/baselines/factory.py)
3. criar o YAML em [configs/models](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/configs/models)
4. rodar `ctmbr train --dataset hm_sample --model <nome>`

Todo modelo precisa implementar:

- `fit(train_context)`
- `recommend(query, k)`

## 13. Testes

Para validar o repositorio:

```powershell
pytest
```

Cobertura atual:

- contrato do dataset canonico
- determinismo do split
- metricas unitarias
- quickstart de integracao ponta a ponta

Arquivos:

- [tests/contracts/test_canonical_contracts.py](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/tests/contracts/test_canonical_contracts.py)
- [tests/contracts/test_split_contracts.py](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/tests/contracts/test_split_contracts.py)
- [tests/unit/test_metrics.py](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/tests/unit/test_metrics.py)
- [tests/integration/test_quickstart.py](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/tests/integration/test_quickstart.py)

## 14. Limitacoes conhecidas da v1

- os datasets incluidos sao samples pequenos
- o CTMBR desta versao e um nucleo hibrido inicial, nao a versao final do paper
- `bprmf`, `lightgcn` e `gru4rec` foram implementados em aproximacoes numericas leves para manter o ambiente executavel
- a calibracao usa categoria do item como proxy
- o debiasing causal e uma aproximacao por propensao inversa baseada em popularidade

## 15. Troubleshooting

### O comando nao existe

Rode:

```powershell
python -m pip install -e .[dev]
```

### O dataset canonico nao foi criado

Confirme:

- se o YAML do dataset existe em `configs/datasets`
- se os arquivos brutos existem em `data/raw/<dataset>`
- se o parser correspondente esta implementado

### Nao apareceu tabela de ablacao

Isso so acontece quando existem pelo menos duas variantes CTMBR concluidas.

### Quero usar dados reais

Substitua os samples em `data/raw` por datasets reais, ajuste o parser se necessario e rode novamente `prepare-data`.
