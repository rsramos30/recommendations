# Research Notes and Technical Rationale

## 1. Pergunta científica operacional

Como modelar recomendação de produtos para próxima cesta separando:

- preferência estável
- intenção recente
- viés de exposição

sem sacrificar reprodutibilidade, interpretabilidade e desempenho em long tail?

## 2. Escolha da formulação

A formulação principal será de **next-basket recommendation** com suporte a cenários item-ranking e item-item como análises auxiliares.

Motivos:
- aproxima melhor o uso real em varejo
- conversa bem com Instacart
- permite incorporar cestas e tempo naturalmente
- mantém ponte clara com o paper

## 3. Arquitetura-alvo do CTMBR

### 3.1 Encoder estrutural

Grafo heterogêneo com nós de usuário, cesta, item, categoria e marca.
Arestas principais:
- user -> basket
- basket -> item
- item -> category
- item -> brand
- item -> item opcional

Objetivo: capturar afinidade estrutural e relações de alta ordem.

### 3.2 Encoder temporal

Modelador da sequência das últimas cestas do usuário.
Primeira escolha: transformer leve ou GRU temporal com embeddings agregados por cesta.

Objetivo: capturar intenção recente e drift de curto prazo.

### 3.3 Encoder multimodal

Representação do item unindo:
- texto
- imagem
- metadados

Objetivo: melhorar representação semântica e apoiar cold/long tail.

### 3.4 Componente causal

Estimativa de propensão de exposição ou aproximação equivalente para reduzir confusão entre observação e preferência.

Objetivo: tornar o score menos dependente de popularidade e logging enviesado.

### 3.5 Módulo explicativo

Explicações por subgrafo/máscara/contrafactual.
Sem depender exclusivamente de t-SNE ou visualizações qualitativas simplistas.

## 4. Estratégia experimental

### Fase A — Base reproduzível

- parser de datasets
- formato canônico
- split cronológico
- baselines tradicionais

### Fase B — Núcleo estrutural

- LightGCN ou variante heterogênea controlada
- comparação com MF/ItemKNN

### Fase C — Tempo

- adição do módulo temporal
- comparação com baseline sequencial

### Fase D — Multimodalidade

- texto + metadados primeiro
- imagem depois, se custo computacional permitir

### Fase E — Debiasing causal

- weighting ou regularização por propensão
- análise de ganho e estabilidade

### Fase F — Explicabilidade

- casos qualitativos
- fidelidade/robustez de explicações se viável

## 5. Decisões iniciais

### Dataset principal
H&M

### Dataset de validação externa
Instacart

### Dataset opcional
Amazon

### Tracking
Preferência inicial: MLflow local ou W&B se o time já usar.

### Baseline sequencial obrigatório
Sugestão inicial: GRU4Rec ou SASRec, sujeito a confirmação.

### Bibliotecas-alvo
- PyTorch
- PyTorch Geometric
- RecBole
- Pandas/Polars
- Hydra ou arquivo YAML simples para configuração

## 6. Riscos técnicos

### Risco 1 — complexidade excessiva cedo demais
Mitigação: construir em camadas e ablações.

### Risco 2 — multimodalidade custosa
Mitigação: começar por texto + metadados e adicionar imagem depois.

### Risco 3 — causalidade mal instrumentada
Mitigação: tratar debiasing como módulo explícito e não vender inferência causal forte sem suporte experimental adequado.

### Risco 4 — drift entre datasets
Mitigação: manter formato canônico e comparar resultados com honestidade, sem forçar equivalência entre tarefas distintas.

## 7. Critérios de publicação interna

O projeto só avança para escrita final quando houver:
- baseline reproduzido
- CTMBR completo ao menos em H&M
- ao menos uma evidência beyond-accuracy consistente
- ao menos um estudo de ablação
- ao menos um caso de explicabilidade auditável

