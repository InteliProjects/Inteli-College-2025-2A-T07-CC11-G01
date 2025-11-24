# Análise Semântica Avançada

## 1. Introdução

Este projeto teve como objetivo aplicar **técnicas de NLP** para agrupar frases semanticamente semelhantes em um dataset de intenções de usuários. A análise permitiu identificar padrões, gerar agrupamentos (clusters) de frases similares e sugerir rótulos automáticos que tornam os dados mais interpretáveis e úteis para aplicações como chatbots, análise de feedbacks e classificadores de intenção.

O código utilizado encontra-se no caminho:
`apps/miscellaneous/analise_clustering.py`

---

## 2. Estrutura de Dados

O arquivo de entrada `combinned_clean.csv` contém diversas representações textuais:

* **text**: frase original;
* **texto\_limpo / text\_limpo**: versões com limpeza básica;
* **tokens**: lista de tokens;
* **tokens\_lematizados**: tokens lematizados (base principal da análise).

Quando a coluna `tokens_lematizados` estava ausente, utilizaram-se `text_limpo`, `texto_limpo` ou, em último caso, `text`. Foi criada a coluna consolidada **`texto_semantico`**, garantindo consistência em todas as etapas seguintes.

---

## 3. Representação Semântica

Os textos foram transformados em **embeddings vetoriais** usando o modelo **Sentence-BERT paraphrase-multilingual-MiniLM-L12-v2**, que suporta português. Cada sentença foi convertida em um vetor de 384 dimensões, normalizado para facilitar o cálculo de similaridade. Essa etapa é crucial para capturar o significado semântico além da superfície lexical.

---

## 4. Redução de Dimensionalidade

Para estabilizar a clusterização e permitir visualização:

* Foi aplicado **UMAP (15 dimensões)** para compactar os embeddings mantendo proximidade semântica.
* Em paralelo, utilizou-se **UMAP 2D** para gerar um mapa visual dos clusters.

---

## 5. Clusterização

O algoritmo escolhido foi o **HDBSCAN**, adequado para alta dimensionalidade e com a vantagem de não exigir número pré-definido de clusters.

* **Parâmetros**: `min_cluster_size=25`, `min_samples=5`.
* Resultado: cada sentença recebeu um **`cluster_id`**, sendo **-1** atribuído a frases classificadas como ruído.
* No total, foram detectados **29 clusters distintos**.

---

## 6. Rotulagem Automática

Para nomear os clusters:

1. Aplicou-se o método **c-TF-IDF (Class-based TF-IDF)**, que identifica termos mais representativos em cada grupo.
2. Foram extraídos de 2 a 3 termos-chave como base do rótulo.
3. Quando havia coluna de **intenção**, adicionou-se o prefixo com a intenção predominante no cluster.

Exemplo:

* Frases como *“não gostei do tamanho”*, *“quero trocar”* → termos principais: `tamanho, nao_gostei, trocar`.
* Intenção predominante: `reclamação`.
* Rótulo sugerido: **`reclamacao_tamanho_nao_gostei`**.

---

## 7. Saídas Geradas

O pipeline produziu três resultados principais:

1. **`semantic_clusters.csv`**

   * Contém colunas originais relevantes + `cluster_id` + `cluster_label_sugerido`.

2. **`clusters_umap.png`**

   * Gráfico bidimensional com pontos coloridos por cluster, como ilustrado abaixo:

   ![clusters](imagem_2025-09-12_003949719.png)

3. **Resumo tabular de clusters**

   * Cada cluster contém informações como: tamanho, intenção predominante, percentual dessa intenção, termos representativos e rótulo sugerido.

---

## 8. Interpretação Prática

A interpretação dos clusters permite transformar agrupamentos estatísticos em **categorias de intenção compreensíveis e aplicáveis**.

* Frases como *“tamanho, não gostei, trocar”* → **`reclamacao_tamanho`** (problemas com adequação do produto).
* Expressões *“entrega, rápido, antes do prazo”* → **`elogio_entrega`** (elogios logísticos).
* Termos como *“reembolso, devolução, estorno”* → **`reclamacao_reembolso`** (questões financeiras/pós-venda).
* Menções a *“qualidade, material, frágil”* → **`reclamacao_qualidade`** (percepção negativa do produto).

Além desses exemplos, a análise mostrou a predominância de clusters como:

* **`duvida_troca_não_de_em`** (351 ocorrências)
* **`duvida_compra_esse_ter_em`** (284 ocorrências)
* **`pedido_sugestao_vestido_esse_vestido_para`** (162 ocorrências)
* **`reclamacao_recebi_produto_embalagem`** (79 ocorrências)

Esses resultados evidenciam o valor da técnica para estruturar grandes volumes de dados textuais e permitir a criação de **fluxos automatizados de resposta, dashboards de monitoramento e insights de negócio**.