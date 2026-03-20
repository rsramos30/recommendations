# Constituição do Projeto

## Artigo I — Research-first

Este repositório existe primariamente para produzir um artigo científico reproduzível sobre recomendação de produtos.
Toda decisão de arquitetura deve priorizar validade experimental, rastreabilidade e reprodutibilidade.

## Artigo II — Cronologia obrigatória

Toda avaliação principal deve usar split cronológico.
É proibido validar o modelo principal apenas com random split.

## Artigo III — Baselines antes de novidade

Nenhum resultado do CTMBR será considerado válido sem comparação contra um conjunto mínimo de baselines reproduzíveis.
Os baselines mínimos são:
- Popularity
- ItemKNN
- BPR-MF
- LightGCN
- um modelo sequencial

## Artigo IV — Beyond-accuracy é requisito

O projeto deve reportar não apenas Recall@K e NDCG@K, mas também:
- cobertura de catálogo
- long-tail recall ou métrica análoga
- novidade/diversidade, quando aplicável
- calibração ou desvio de calibração
- robustez temporal

## Artigo V — Sem misturar hipótese com conveniência

Toda hipótese científica deve ser explicitada separadamente de escolhas de implementação.
O repositório não deve tratar decisão de stack como contribuição científica.

## Artigo VI — Reprodutibilidade mínima

Todo experimento principal deve registrar:
- dataset e versão
- split utilizado
- seed
- hiperparâmetros
- commit do código
- artefatos produzidos

## Artigo VII — Explicabilidade auditável

Visualizações 2D de embeddings não contam como evidência principal de explicabilidade.
Explicações devem ser ligadas a subgrafos, features, contrafactuais ou mecanismos formais equivalentes.

## Artigo VIII — Escopo disciplinado

Este projeto não deve escorregar para SaaS, billing, auth multi-tenant, painel comercial ou integrações externas não necessárias ao artigo.
Interface web só será permitida se acelerar experimento, inspeção ou geração de figuras.

## Artigo IX — Escrita contínua

Toda fase experimental deve gerar artefatos consumíveis diretamente pelo manuscrito.
Se uma tarefa não produz evidência para o paper, sua prioridade deve ser reavaliada.

