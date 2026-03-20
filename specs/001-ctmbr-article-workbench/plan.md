# Implementation Plan: CTMBR Article Workbench

**Branch**: `001-ctmbr-article-workbench`  
**Implementation Mode**: Research-first  
**Primary Outcome**: Repositório reproduzível que gere evidência experimental e material de manuscrito.

---

## 1. Resumo executivo

O projeto será implementado como um workbench modular de pesquisa em Python, orientado por datasets canônicos, splits cronológicos, pipeline unificado de treino/avaliação e export de artefatos para o paper.

A implementação será faseada para evitar complexidade prematura.
A primeira meta não é o modelo completo, mas a **linha de base reproduzível**.

---

## 2. Escolhas técnicas principais

### Linguagem
- Python 3.11+

### Frameworks centrais
- PyTorch
- PyTorch Geometric
- RecBole

### Dados
- Pandas ou Polars
- arquivos Parquet para datasets canônicos

### Tracking
- MLflow local ou W&B

### Configuração
- YAML + Hydra opcional

### Saídas do paper
- CSV
- Markdown
- PNG/PDF/SVG para figuras

---

## 3. Estrutura sugerida do repositório

```text
repo/
  configs/
    datasets/
    models/
    experiments/
  data/
    raw/
    canonical/
    splits/
  notebooks/
  src/
    ctmbr/
      data/
      baselines/
      models/
      training/
      evaluation/
      explain/
      export/
      utils/
  tests/
    contracts/
    integration/
    unit/
  outputs/
    runs/
    figures/
    tables/
    summaries/
  paper/
    outline/
    figures/
    tables/
```

---

## 4. Fases de implementação

## Fase 0 — Fundação reproduzível

### Objetivo
Criar a espinha dorsal do repositório.

### Entregáveis
- estrutura de pastas
- ambiente Python
- config base
- logger
- registry simples de experimentos
- testes básicos de smoke

### Gate de saída
- comandos principais executam sem erro
- estrutura de outputs existe

---

## Fase 1 — Dados e splits

### Objetivo
Padronizar H&M e Instacart em formato canônico.

### Entregáveis
- parser H&M
- parser Instacart
- validação de schema
- gerador de split cronológico
- persistência de metadados do split

### Gate de saída
- datasets canônicos gerados
- split cronológico reproduzível para ambos

---

## Fase 2 — Baselines

### Objetivo
Estabelecer referência comparativa.

### Entregáveis
- Popularity
- ItemKNN
- BPR-MF
- LightGCN
- baseline sequencial (a confirmar)
- relatório padronizado por baseline

### Gate de saída
- tabela baseline-v1 produzida para H&M

---

## Fase 3 — Núcleo estrutural do CTMBR

### Objetivo
Construir o encoder estrutural em grafo heterogêneo.

### Entregáveis
- views derivadas do grafo
- encoder estrutural
- treino inicial
- comparação contra LightGCN e MF

### Gate de saída
- run estrutural válido com métricas top-K

---

## Fase 4 — Módulo temporal

### Objetivo
Incorporar intenção recente.

### Entregáveis
- temporal sequence view
- agregação por cesta
- encoder temporal
- mecanismo de fusão com estrutural

### Gate de saída
- ablação mostrando efeito do módulo temporal

---

## Fase 5 — Módulo multimodal

### Objetivo
Adicionar semântica do item.

### Entregáveis
- embeddings textuais e metadados
- embeddings visuais se viável
- alinhamento/fusão multimodal

### Gate de saída
- experimento multimodal com ganho ou discussão técnica honesta

---

## Fase 6 — Debiasing causal

### Objetivo
Separar observação de preferência, de forma operacional.

### Entregáveis
- estimativa de propensão ou proxy equivalente
- weighting/regularização no training step
- comparação com versão sem debiasing

### Gate de saída
- análise honesta do efeito do módulo causal

---

## Fase 7 — Explicabilidade e export para paper

### Objetivo
Gerar evidência interpretável e artefatos de manuscrito.

### Entregáveis
- explicações por subgrafo/máscara
- casos contrafactuais
- tabelas exportadas
- figuras exportadas
- resumo Markdown por experimento

### Gate de saída
- manuscrito consegue ser preenchido diretamente com outputs

---

## 5. Geração de artefatos obrigatórios

Cada run principal deve gerar:
- config congelada
- métricas em JSON/CSV
- curvas de treino
- ranking outputs amostrais
- sumário Markdown
- referência ao commit

Runs candidatos a entrar no paper devem ainda gerar:
- tabela comparativa formatada
- figura principal
- texto-resumo de 5 a 10 linhas

---

## 6. Estratégia de testes

### Contract tests
- schema dos datasets canônicos
- schema de outputs experimentais

### Integration tests
- ingestão completa de uma amostra pequena
- split cronológico
- treino smoke de baseline
- export de tabela/figura

### Unit tests
- funções de ranking
- métricas
- transformações de dados
- fusão de embeddings

---

## 7. Critérios de qualidade

- nenhum experimento principal sem seed registrada
- nenhum resultado principal sem split documentado
- nenhum gráfico principal sem script reexecutável
- nenhuma conclusão baseada só em visualização qualitativa fraca

---

## 8. Complexidade rastreada

### Complexidade aceitável
- uso simultâneo de PyTorch, PyG e RecBole
- múltiplos datasets
- vários módulos no CTMBR

### Complexidade adiada
- serviço online
- APIs externas
- painel web completo
- arquitetura distribuída

---

## 9. Ordem de criação de arquivos

1. contratos e schemas
2. testes de contrato e integração
3. parsers e formato canônico
4. baselines
5. CTMBR estrutural
6. CTMBR temporal
7. multimodalidade
8. debiasing
9. explicabilidade
10. export para paper

---

## 10. Saída mínima para submissão interna

O projeto atinge um marco aceitável quando produzir:

- 1 tabela principal comparando baselines e CTMBR
- 1 tabela de ablação
- 1 análise de long tail
- 1 estudo de explicabilidade
- 1 outline de paper preenchido em grande parte

