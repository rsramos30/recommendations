# Contract: Experiment Run Artifact

## Objetivo

Padronizar a saída mínima de qualquer execução experimental.

## Estrutura por run

```text
outputs/runs/<run_id>/
  config.yaml
  metadata.json
  metrics.json
  metrics.csv
  training_curves.json
  summary.md
  checkpoints/
  explanations/
  tables/
  figures/
```

## metadata.json

Campos obrigatórios:
- `run_id`
- `model_name`
- `dataset_name`
- `dataset_version`
- `split_id`
- `seed`
- `commit_hash`
- `started_at`
- `finished_at`
- `status`

## metrics.json

Campos obrigatórios:
- `primary_metrics`
- `secondary_metrics`
- `slice_metrics`

Exemplo de métricas primárias:
- `recall@10`
- `ndcg@10`

Exemplo de métricas secundárias:
- `catalog_coverage`
- `long_tail_recall@10`
- `calibration_error`

## summary.md

Deve conter:
- objetivo do run
- configuração resumida
- principais métricas
- interpretação curta
- recomendação de uso no paper: `none`, `candidate`, `paper-main`, `paper-appendix`

## Regras de validação

- toda execução concluída precisa gerar `metadata.json`, `metrics.json` e `summary.md`
- toda métrica principal reportada no paper deve existir em `metrics.json`
- artefatos citados em `summary.md` devem existir no diretório do run

