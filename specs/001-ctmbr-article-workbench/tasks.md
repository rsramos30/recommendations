# Tasks: CTMBR Article Workbench

## Convenções

- `[P]` = pode ser feito em paralelo
- `A` = alta prioridade
- `M` = média prioridade
- `B` = baixa prioridade

---

## Fase 0 — Fundação

- [ ] A-001 Criar estrutura base do repositório em `src/`, `tests/`, `configs/`, `outputs/`, `paper/`
- [ ] A-002 Configurar ambiente Python e arquivo de dependências
- [ ] A-003 Configurar logger estruturado
- [ ] A-004 Criar utilitário de IDs de run e persistência de metadados
- [ ] A-005 [P] Criar testes smoke de inicialização do projeto
- [ ] A-006 [P] Criar CLI mínima para `prepare-data`, `train`, `evaluate`, `export-paper`

## Fase 1 — Dados

- [ ] A-010 Implementar schema validator para dataset canônico
- [ ] A-011 Implementar parser H&M
- [ ] A-012 Implementar parser Instacart
- [ ] A-013 [P] Criar datasets de amostra reduzida para smoke tests
- [ ] A-014 Implementar persistência em Parquet do formato canônico
- [ ] A-015 Implementar `dataset_manifest.json`
- [ ] A-016 Implementar gerador de split cronológico
- [ ] A-017 [P] Implementar teste de determinismo do split
- [ ] A-018 Implementar registry de splits

## Fase 2 — Avaliação base

- [ ] A-020 Implementar pipeline comum de ranking/evaluation
- [ ] A-021 Implementar Recall@K
- [ ] A-022 Implementar NDCG@K
- [ ] A-023 Implementar cobertura de catálogo
- [ ] A-024 Implementar métrica de long tail
- [ ] A-025 [NEEDS CLARIFICATION] Escolher e implementar métrica de calibração
- [ ] A-026 Implementar export padronizado de métricas

## Fase 3 — Baselines

- [ ] A-030 Implementar Popularity baseline
- [ ] A-031 Implementar ItemKNN baseline
- [ ] A-032 Implementar BPR-MF baseline
- [ ] A-033 Integrar LightGCN baseline
- [ ] A-034 [NEEDS CLARIFICATION] Escolher baseline sequencial obrigatório
- [ ] A-035 Integrar baseline sequencial
- [ ] A-036 Gerar tabela comparativa baseline-v1 para H&M
- [ ] A-037 Repetir baseline-v1 em Instacart

## Fase 4 — CTMBR estrutural

- [ ] A-040 Implementar `HeterogeneousGraphView`
- [ ] A-041 Implementar encoder estrutural
- [ ] A-042 Implementar training loop estrutural
- [ ] A-043 Comparar estrutural vs LightGCN
- [ ] A-044 Gerar tabela estrutural-v1

## Fase 5 — CTMBR temporal

- [ ] A-050 Implementar `TemporalSequenceView`
- [ ] A-051 Implementar agregação por cesta
- [ ] A-052 Implementar encoder temporal
- [ ] A-053 Implementar mecanismo de fusão estrutural + temporal
- [ ] A-054 Rodar ablação sem temporal
- [ ] A-055 Gerar tabela de ablação temporal

## Fase 6 — Multimodalidade

- [ ] M-060 Implementar pipeline textual dos itens
- [ ] M-061 Implementar vetorização de metadados
- [ ] M-062 Implementar fusão multimodal inicial
- [ ] M-063 [P] Implementar embeddings visuais se viável
- [ ] M-064 Rodar experimento multimodal-v1
- [ ] M-065 Gerar análise de cold/long tail com multimodalidade

## Fase 7 — Debiasing causal

- [ ] M-070 Definir proxy operacional de exposição
- [ ] M-071 Implementar estimativa de propensão ou weighting equivalente
- [ ] M-072 Integrar termo causal ao training loop
- [ ] M-073 Rodar comparação com/sem debiasing
- [ ] M-074 Gerar nota metodológica sobre limitações causais

## Fase 8 — Explicabilidade

- [ ] M-080 [NEEDS CLARIFICATION] Escolher método explicativo padrão
- [ ] M-081 Implementar geração de explicação por predição
- [ ] M-082 Implementar caso contrafactual mínimo
- [ ] M-083 Exportar artefatos explicativos
- [ ] M-084 Escrever resumo interpretativo para uso no paper

## Fase 9 — Manuscrito

- [ ] A-090 Implementar export de tabelas em CSV e Markdown
- [ ] A-091 Implementar export de figuras
- [ ] A-092 Implementar geração de `summary.md` por run
- [ ] A-093 Preencher `paper/` com outputs principais
- [ ] A-094 Atualizar `docs/manuscript-outline.md`
- [ ] A-095 Escrever resumo executivo dos resultados

## Fase 10 — Consolidação

- [ ] A-100 Rodar experimento principal final em H&M
- [ ] A-101 Rodar validação externa em Instacart
- [ ] A-102 Fechar tabela principal do paper
- [ ] A-103 Fechar tabela de ablação
- [ ] A-104 Fechar figura de explicabilidade
- [ ] A-105 Revisar riscos, limitações e ameaças à validade

---

## Ordem sugerida de execução no Codex

1. Fase 0
2. Fase 1
3. Fase 2
4. Fase 3
5. Validar baseline-v1
6. Fase 4
7. Fase 5
8. Fase 6
9. Fase 7
10. Fase 8
11. Fase 9
12. Fase 10

