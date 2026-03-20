# Contract: Canonical Dataset

## Objetivo

Definir o formato mínimo persistido para qualquer dataset usado pelo workbench.

## Arquivos mínimos

- `users.parquet`
- `items.parquet`
- `baskets.parquet`
- `basket_items.parquet`
- `dataset_manifest.json`

## users.parquet

Campos obrigatórios:
- `user_id` (string)

Campos opcionais:
- `attributes_json` (string/json)

## items.parquet

Campos obrigatórios:
- `item_id` (string)

Campos opcionais:
- `title` (string)
- `description` (string)
- `brand` (string)
- `category` (string)
- `metadata_json` (string/json)

## baskets.parquet

Campos obrigatórios:
- `basket_id` (string)
- `user_id` (string)
- `timestamp` (timestamp)

Campos opcionais:
- `context_json` (string/json)

## basket_items.parquet

Campos obrigatórios:
- `basket_id` (string)
- `item_id` (string)

Campos opcionais:
- `quantity` (numeric)
- `position` (integer)

## dataset_manifest.json

Campos obrigatórios:
- `dataset_name`
- `dataset_version`
- `source`
- `license`
- `created_at`
- `row_counts`
- `time_range`

## Regras de validação

- todos os `basket_id` em `basket_items.parquet` devem existir em `baskets.parquet`
- todos os `item_id` em `basket_items.parquet` devem existir em `items.parquet`
- todos os `user_id` em `baskets.parquet` devem existir em `users.parquet`
- timestamps não podem ser nulos

