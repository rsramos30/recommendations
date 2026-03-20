# CTMBR Article Workbench

Workbench de pesquisa para o artigo `CTMBR: Counterfactual Temporal Multimodal Basket Recommender`.

O repositorio agora contem uma implementacao MVP executavel do fluxo descrito no kit de especificacao:

- ingestao e normalizacao de datasets para formato canonico
- split cronologico persistido e deterministico
- pipeline unico de treino e avaliacao
- baselines comparaveis
- modelo inicial CTMBR com modulos configuraveis
- explicabilidade exportavel
- tabelas, figuras e sumarios para o manuscrito

## Estrutura principal

```text
configs/      # datasets, modelos e experimentos
data/         # raw samples, datasets canonicos e splits
docs/         # outline do manuscrito
outputs/      # runs, tabelas, figuras e sumarios
paper/        # artefatos copiados para uso no artigo
src/ctmbr/    # implementacao do workbench
tests/        # contratos, unitarios e integracao
```

## O que foi implementado

- CLI `ctmbr` com `prepare-data`, `train`, `evaluate` e `export-paper`
- parsers para `hm_sample` e `instacart_sample`
- contrato do dataset canonico em Parquet
- registro local de runs em `outputs/runs/<run_id>/`
- metricas `Recall@K`, `NDCG@K`, cobertura, long tail e calibracao
- baselines `Popularity`, `ItemKNN`, `BPRMF`, `LightGCN` e baseline sequencial
- modelo `CTMBR` com sinais estrutural, temporal, multimodal e debiasing
- explicacao por itens de suporte e contrafactual minimo
- export de benchmark para `outputs/` e `paper/`

## Decisoes da v1

- tracking local em disco
- calibracao por divergencia Jensen-Shannon entre distribuicoes de categoria
- baseline sequencial entregue como aproximacao baseada em transicoes
- implementacao sem dependencia obrigatoria de `torch`

## Quickstart

```bash
python -m pip install -e .[dev]
ctmbr prepare-data --dataset hm_sample
ctmbr train --dataset hm_sample --model popularity
ctmbr train --dataset hm_sample --model ctmbr_full
ctmbr export-paper --dataset hm_sample
pytest
```

Manual completo:
- [docs/manual-de-uso.md](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/docs/manual-de-uso.md)

## Integracao com Spec Kit

Este repositorio agora tambem esta acoplado ao Spec Kit com:

- [/.specify](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/.specify) para scripts e templates do fluxo spec-driven
- [/.codex/commands](C:/Users/Rodrigo/recomendacoes/ctmbr-article-spec-kit/.codex/commands) com comandos `/speckit.*` para uso no Codex

Fluxo tipico no agente:

- `/speckit.constitution`
- `/speckit.specify`
- `/speckit.clarify`
- `/speckit.plan`
- `/speckit.tasks`
- `/speckit.implement`

## Modelos disponiveis

- `popularity`
- `itemknn`
- `bprmf`
- `lightgcn`
- `gru4rec`
- `ctmbr_full`
- `ctmbr_no_temporal`
- `ctmbr_no_multimodal`
- `ctmbr_no_causal`

## Artefatos gerados por run

Cada run concluido gera, no minimo:

- `config.yaml`
- `metadata.json`
- `metrics.json`
- `metrics.csv`
- `training_curves.json`
- `summary.md`
- `predictions_valid.parquet` e `predictions_test.parquet` quando aplicavel
- `tables/` e `figures/`
- `explanations/` para runs CTMBR

## Referencias do spec

- `memory/constitution.md`
- `specs/001-ctmbr-article-workbench/spec.md`
- `specs/001-ctmbr-article-workbench/plan.md`
- `specs/001-ctmbr-article-workbench/tasks.md`
- `docs/manuscript-outline.md`
