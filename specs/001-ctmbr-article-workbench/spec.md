# Feature Specification: CTMBR Article Workbench

**Feature Branch**: `001-ctmbr-article-workbench`  
**Status**: Draft  
**Owner**: Research track  
**Primary Goal**: Construir um workbench de pesquisa reproduzível para desenvolver, avaliar e documentar o modelo CTMBR para submissão a periódico de alto impacto.

---

## 1. Contexto

O projeto pretende transformar a proposta **Counterfactual Temporal Multimodal Basket Recommender (CTMBR)** em um sistema de pesquisa executável, com foco em:

- recomendação orientada a cesta
- dinâmica temporal
- sinais multimodais
- debiasing de exposição
- explicabilidade auditável

O workbench deve servir como base para gerar o artigo, tabelas, figuras, ablações e evidências experimentais.

---

## 2. Problema do usuário

O pesquisador precisa de um ambiente único para:

1. importar datasets públicos relevantes
2. reproduzir baselines consolidados
3. treinar um modelo novo com protocolo experimental confiável
4. comparar resultados de forma consistente
5. gerar artefatos diretamente aproveitáveis no manuscrito

Sem esse workbench, o projeto tende a dispersar entre notebooks isolados, scripts ad hoc e resultados difíceis de reproduzir.

---

## 3. Escopo da feature

### Incluído

- pipeline de ingestão e padronização de datasets públicos
- geração de splits cronológicos
- implementação/reprodução de baselines
- implementação do modelo CTMBR
- avaliação offline com métricas top-K e beyond-accuracy
- estudos de ablação
- geração de explicações e contrafactuais
- export de figuras, tabelas e resumos para o paper
- estrutura de diretórios e artefatos consistente com fluxo de pesquisa

### Não incluído

- SaaS comercial
- API pública multi-tenant
- autenticação de usuários externos
- billing, rate limiting ou SLA
- dashboard comercial para clientes
- integração com apps de terceiros em produção

---

## 4. Hipótese científica

Separar explicitamente **preferência estável**, **intenção recente** e **viés de exposição**, enriquecendo a representação do item com sinais multimodais e avaliando tudo sob split cronológico, produzirá um sistema mais robusto e mais informativo do que abordagens que aprendem apenas um score implícito único.

---

## 5. Usuários e personas

### Persona principal — Pesquisador principal

Quer provar uma hipótese de recomendação e escrever o artigo.
Precisa de rastreabilidade, repetibilidade e export de resultados.

### Persona secundária — Engenheiro de ML acadêmico

Quer uma base limpa para implementar, treinar e medir modelos sem quebrar o protocolo experimental.

### Persona terciária — Coautor

Quer navegar os resultados, ler tabelas, revisar ablações e usar os artefatos para escrever metodologia e resultados.

---

## 6. User stories

### US-01 — Importar datasets

Como pesquisador, quero importar datasets públicos de recomendação para comparar o modelo proposto em cenários distintos.

**Critérios de aceitação**
- O sistema deve aceitar pelo menos H&M e Instacart na primeira fase.
- Deve existir um formato interno padronizado para usuários, itens, cestas, interações e timestamps.
- Falhas de parsing devem ser registradas com logs compreensíveis.

### US-02 — Gerar splits confiáveis

Como pesquisador, quero gerar splits cronológicos reproduzíveis para evitar avaliação artificialmente otimista.

**Critérios de aceitação**
- O split principal deve ser cronológico.
- Seeds e parâmetros do split devem ser persistidos.
- O sistema deve impedir, por padrão, que o benchmark principal rode só com random split.

### US-03 — Rodar baselines

Como pesquisador, quero reproduzir baselines fortes para estabelecer referência comparativa.

**Critérios de aceitação**
- O sistema deve treinar Popularity, ItemKNN, BPR-MF e LightGCN.
- Pelo menos um baseline sequencial deve ser suportado.
- O resultado de cada baseline deve gerar relatório padronizado.

### US-04 — Treinar CTMBR

Como pesquisador, quero treinar o modelo CTMBR com módulos configuráveis para testar minha hipótese.

**Critérios de aceitação**
- Deve ser possível ativar ou desativar módulos do CTMBR.
- O run deve registrar hiperparâmetros, seed, dataset, commit e artefatos.
- O treinamento deve gerar checkpoints e métricas por época.

### US-05 — Avaliar beyond-accuracy

Como pesquisador, quero avaliar não só ranking top-K, mas também qualidade estrutural do sistema de recomendação.

**Critérios de aceitação**
- O sistema deve calcular Recall@K e NDCG@K.
- O sistema deve calcular cobertura de catálogo.
- O sistema deve calcular uma métrica de long-tail e uma métrica de calibração ou compatível.

### US-06 — Explicar recomendações

Como pesquisador, quero inspecionar explicações da recomendação para sustentar a discussão científica.

**Critérios de aceitação**
- O sistema deve gerar explicação por subgrafo ou máscara equivalente.
- O sistema deve permitir pelo menos um experimento contrafactual.
- Explicações devem ser exportáveis para uso no manuscrito.

### US-07 — Produzir artefatos do paper

Como coautor, quero gerar figuras, tabelas e resumos padronizados para escrever o artigo com menos retrabalho.

**Critérios de aceitação**
- O sistema deve exportar tabelas principais em CSV e Markdown.
- O sistema deve exportar figuras em formato publicável.
- Deve existir um resumo textual automático por experimento.

---

## 7. Requisitos funcionais

### FR-01 — Camada de dados

O sistema deve oferecer pipeline de ingestão e normalização para datasets públicos de recomendação.

### FR-02 — Formato canônico

O sistema deve converter datasets brutos para um formato canônico interno orientado a usuário, item, cesta, interação, timestamp e metadados.

### FR-03 — Splits reprodutíveis

O sistema deve gerar splits cronológicos reprodutíveis e persistir seus metadados.

### FR-04 — Registro de experimentos

Todo experimento deve registrar configuração, seed, dados, modelo, métricas e artefatos.

### FR-05 — Baselines

O sistema deve suportar execução padronizada de baselines definidos pela constituição.

### FR-06 — CTMBR configurável

O sistema deve suportar treino do CTMBR com módulos configuráveis de:
- encoder estrutural
- encoder temporal
- encoder multimodal
- componente causal/debiasing
- explicabilidade

### FR-07 — Avaliação padronizada

O sistema deve produzir relatórios comparáveis entre modelos e datasets.

### FR-08 — Explicabilidade

O sistema deve gerar saídas interpretáveis ligadas à predição, evitando depender apenas de visualização qualitativa superficial.

### FR-09 — Export

O sistema deve exportar artefatos para o manuscrito em formatos abertos.

---

## 8. Requisitos não funcionais

### NFR-01 — Reprodutibilidade

Dois runs com mesma seed, mesma versão de dados e mesma configuração devem produzir variação aceitável e documentada.

### NFR-02 — Auditabilidade

Cada resultado principal deve ser rastreável até código, dados e configuração.

### NFR-03 — Modularidade

Baselines e CTMBR devem compartilhar o mesmo protocolo de dados e avaliação sempre que possível.

### NFR-04 — Legibilidade científica

A estrutura do projeto deve favorecer escrita e revisão de artigo, não apenas execução de código.

### NFR-05 — Controle de escopo

O projeto deve evitar expansão prematura para requisitos de produto comercial.

---

## 9. Dados mínimos necessários

### Dataset principal
- H&M Personalized Fashion Recommendations

### Dataset de validação externa
- Instacart Online Grocery Shopping Dataset 2017

### Dataset opcional
- Amazon Product Data

---

## 10. Resultados esperados

Ao final da primeira iteração completa, o projeto deve produzir:

1. tabela comparativa entre baselines e CTMBR
2. estudo de ablação dos módulos do CTMBR
3. análise temporal por janela
4. estudo de long tail
5. evidência de explicabilidade auditável
6. seções de método e resultados alimentadas por artefatos do repositório

---

## 11. Riscos e ambiguidades atuais

- [NEEDS CLARIFICATION: qual baseline sequencial será obrigatório na v1?]
- [NEEDS CLARIFICATION: a calibração será medida por qual métrica exata na v1?]
- [NEEDS CLARIFICATION: qual método explicativo será adotado como padrão, PGExplainer, GNNExplainer ou outro?]
- [NEEDS CLARIFICATION: haverá W&B, MLflow ou tracking local simples na v1?]
- [NEEDS CLARIFICATION: o dataset Amazon entrará já na v1 ou só após validação em H&M + Instacart?]

---

## 12. Checklist de completude

- [x] foco no que e por quê
- [x] escopo de pesquisa separado de produto comercial
- [x] user stories com critérios de aceitação
- [x] requisitos funcionais e não funcionais
- [x] hipóteses e resultados esperados
- [ ] remover todos os `[NEEDS CLARIFICATION]` antes da implementação final

