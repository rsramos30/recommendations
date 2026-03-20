# Data Model

## 1. Entidades principais

### Dataset
Representa um corpus experimental.

Campos mínimos:
- `dataset_id`
- `name`
- `version`
- `source`
- `raw_path`
- `canonical_path`
- `license`
- `created_at`

### User
Representa um usuário anônimo ou pseudonimizado.

Campos mínimos:
- `user_id`
- `dataset_id`
- `attributes` (opcional)

### Item
Representa um produto.

Campos mínimos:
- `item_id`
- `dataset_id`
- `title`
- `description`
- `brand`
- `category`
- `price_bucket` (opcional)
- `metadata_json`

### Basket
Representa uma cesta ou pedido agrupado temporalmente.

Campos mínimos:
- `basket_id`
- `dataset_id`
- `user_id`
- `timestamp`
- `channel` (opcional)
- `context_json` (opcional)

### BasketItem
Relaciona item à cesta.

Campos mínimos:
- `basket_id`
- `item_id`
- `quantity` (opcional)
- `position` (opcional)

### InteractionEvent
Representa evento observável quando existir no dataset.

Campos mínimos:
- `event_id`
- `dataset_id`
- `user_id`
- `item_id`
- `event_type`
- `timestamp`
- `context_json`

### CanonicalSplit
Representa um split experimental.

Campos mínimos:
- `split_id`
- `dataset_id`
- `split_type` (`chronological`, `random`, etc.)
- `seed`
- `parameters_json`
- `train_ref`
- `valid_ref`
- `test_ref`

### ModelConfig
Representa uma configuração de modelo.

Campos mínimos:
- `model_config_id`
- `model_name`
- `config_json`
- `created_at`

### ExperimentRun
Representa uma execução experimental.

Campos mínimos:
- `run_id`
- `dataset_id`
- `split_id`
- `model_config_id`
- `commit_hash`
- `seed`
- `status`
- `started_at`
- `finished_at`
- `artifact_path`

### MetricRecord
Representa uma métrica associada a um experimento.

Campos mínimos:
- `run_id`
- `metric_name`
- `metric_value`
- `split_partition`
- `k` (opcional)
- `slice_name` (opcional)

### ExplanationRecord
Representa uma explicação gerada para uma predição.

Campos mínimos:
- `explanation_id`
- `run_id`
- `user_id`
- `target_item_id`
- `method`
- `artifact_ref`
- `summary_text`

### ManuscriptArtifact
Representa um artefato exportável para o paper.

Campos mínimos:
- `artifact_id`
- `run_id`
- `artifact_type` (`figure`, `table`, `markdown-summary`)
- `title`
- `path`
- `description`

## 2. Relacionamentos

- Um `Dataset` possui muitos `User`, `Item`, `Basket`, `InteractionEvent`, `CanonicalSplit` e `ExperimentRun`.
- Um `Basket` pertence a um `User` e contém muitos `BasketItem`.
- Um `ExperimentRun` referencia um `Dataset`, um `CanonicalSplit` e um `ModelConfig`.
- Um `ExperimentRun` gera muitos `MetricRecord`, `ExplanationRecord` e `ManuscriptArtifact`.

## 3. Derivados importantes

### HeterogeneousGraphView
Visão derivada usada para treino do encoder estrutural.

Componentes:
- nós de usuário
- nós de cesta
- nós de item
- nós de categoria
- nós de marca
- arestas derivadas dos relacionamentos canônicos

### TemporalSequenceView
Visão derivada com janelas das últimas cestas do usuário.

Campos mínimos:
- `user_id`
- `ordered_baskets`
- `time_gaps`
- `sequence_length`

### MultimodalItemView
Visão derivada para cada item.

Campos mínimos:
- `item_id`
- `text_embedding_ref`
- `image_embedding_ref` (opcional)
- `metadata_vector_ref`

## 4. Restrições

- IDs devem ser estáveis dentro do dataset canônico.
- Timestamps devem ser normalizados para um fuso consistente.
- A geração de split deve ser determinística sob mesma seed e mesmos parâmetros.
- Todo `ExperimentRun` deve apontar para artefatos persistidos.

