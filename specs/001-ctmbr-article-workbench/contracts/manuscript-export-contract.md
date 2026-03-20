# Contract: Manuscript Export

## Objetivo

Definir os artefatos mínimos exportáveis diretamente para o manuscrito.

## Tabelas mínimas

### Table A — Main benchmark
Colunas mínimas:
- `dataset`
- `model`
- `recall@10`
- `ndcg@10`
- `catalog_coverage`
- `long_tail_recall@10`
- `notes`

### Table B — Ablation
Colunas mínimas:
- `variant`
- `recall@10`
- `ndcg@10`
- `delta_vs_full`
- `notes`

### Table C — Temporal robustness
Colunas mínimas:
- `time_window`
- `model`
- `recall@10`
- `ndcg@10`
- `drift_note`

## Figuras mínimas

- curva de treino/validação do melhor run
- gráfico comparativo entre baselines e CTMBR
- figura de explicabilidade ou contrafactual

## Resumo textual mínimo por artefato principal

Cada tabela ou figura principal deve ter um `.md` associado contendo:
- título
- o que mostra
- por que importa
- interpretação curta
- limitações

## Regras de validação

- nenhum artefato principal do paper sem arquivo-fonte reexecutável
- nenhuma tabela principal sem origem rastreável a um `run_id`
- nenhuma figura principal sem descrição em Markdown

