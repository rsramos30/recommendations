# Manuscript Outline

## Título provisório

CTMBR: Counterfactual Temporal Multimodal Basket Recommender for Product Recommendation Under Temporal Drift and Exposure Bias

## Resumo

### Problema
Preencher após resultados.

### Método
Modelo que separa preferência estável, intenção recente e viés de exposição, com enriquecimento multimodal e avaliação cronológica.

### Resultados
Preencher com tabela principal.

### Conclusão
Preencher após estudo de ablação e explicabilidade.

---

## 1. Introdução

### 1.1 Motivação
- recomendação observacional mistura preferência e exposição
- datasets de varejo apresentam esparsidade e drift temporal
- avaliações simplificadas inflacionam conclusões

### 1.2 Gap
- muitos trabalhos não separam claramente componentes estáveis e recentes
- multimodalidade e causalidade nem sempre entram sob protocolo experimental rigoroso
- explicabilidade frequentemente é fraca ou apenas qualitativa

### 1.3 Contribuições
- workbench reproduzível
- CTMBR
- protocolo cronológico
- beyond-accuracy
- explicabilidade auditável

---

## 2. Trabalhos relacionados

### 2.1 Recommendation with GNNs
### 2.2 Sequential / temporal recommendation
### 2.3 Multimodal recommendation
### 2.4 Causal debiasing in recommender systems
### 2.5 Explainable recommendation

---

## 3. Método

### 3.1 Formulação do problema
### 3.2 Grafo heterogêneo
### 3.3 Módulo temporal
### 3.4 Módulo multimodal
### 3.5 Debiasing de exposição
### 3.6 Função objetivo
### 3.7 Explicabilidade

---

## 4. Experimental Setup

### 4.1 Datasets
- H&M
- Instacart
- Amazon opcional

### 4.2 Split protocol
- cronológico
- seeds
- janelas

### 4.3 Baselines
- Popularity
- ItemKNN
- BPR-MF
- LightGCN
- baseline sequencial

### 4.4 Métricas
- Recall@K
- NDCG@K
- cobertura
- long tail
- calibração
- robustez temporal

---

## 5. Resultados

### 5.1 Main benchmark
Inserir Table A.

### 5.2 Ablation
Inserir Table B.

### 5.3 Temporal robustness
Inserir Table C.

### 5.4 Explainability cases
Inserir figura/casos principais.

---

## 6. Discussão

### 6.1 O que funcionou
### 6.2 O que não funcionou
### 6.3 Limitações do componente causal
### 6.4 Trade-offs entre robustez e custo

---

## 7. Threats to validity

### 7.1 Dataset bias
### 7.2 Proxy bias
### 7.3 Metric sensitivity
### 7.4 Generalização limitada

---

## 8. Conclusão

Retomar hipótese, contribuições e próximos passos.

---

## Apêndice sugerido

- hiperparâmetros
- seeds
- detalhes de hardware
- artefatos adicionais
- exemplos de explicação

