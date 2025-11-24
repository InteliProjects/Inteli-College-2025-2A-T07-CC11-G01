# Sistema de Respostas Contextuais

O sistema visa fornecer recomendações considerando o catálogo disponível e o perfil da cliente, a partir de informações fornecidas durante a conversa. O notebook `llm-mistral.ipynb` contém a implementação do modelo adaptado para o estilo de linguagem proprio da Curadobia. O modelo base foi o mistralai/Mistral-7B-Instruct-v0.2, juntamente com o LoRA(Low-Rank Adaptation), técnica para reduzir custo computacional e postado no endereço https://huggingface.co/Dri262626/mistral_curadobia.

## O que este sistema faz (notebooks/Sprint 3/Chat_contextual.pynb)

1. **Recupera contexto** (RAG): busca trechos relevantes no corpus (produtos, FAQs, regras de estilo/tamanho).
2. **Identifica a intenção** da pergunta:

   * **tamanhos** (grade da peça + dica por medidas/modelagem),
   * **combinações** (looks com base em regras e tags do catálogo),
   * **lista de produtos** (com filtro opcional por LLM),
   * **FAQ** geral.
3. **Gera a resposta** já formatada:

   * usa **perfil** quando fornecido (`estilo`, `medidas`) para personalizar o texto (ex.: dica de caimento);
   * cruza com o **catálogo** (grade/tags/descrição) para ser factual;
   * (opcional) uma **LLM** reescreve no tom da marca mantendo os fatos.

```
Usuário → rag_chat(..) → Router de intenção
               ├─ tamanhos → RAG → formatador_sizes (+perfil)
               ├─ combinações → RAG → formatador_combination (+catálogo)
               ├─ listar produtos → NL→filtros (LLM/heurística) → filtra catalog.csv
               └─ FAQ → RAG → formatador_faq
                                   ↓
                          (opcional) LLM para reescrita e adequação com o contexto
```

---

### ✅ Geração de sugestões com base no **perfil da cliente**

* O `profile` (`{"estilo": "...", "medidas": {...}}`) é anexado à consulta de busca e também usado nos **formatadores**:

  * **Tamanhos**: além de retornar `Tamanhos disponíveis: ...`, o sistema gera **dica de caimento** com base em `busto_cm`, `cintura_cm`, etc. (ex.: “modelagem ampla; para caimento justo, considere um tamanho abaixo”).
  * **Combinações**: a resposta prioriza peças e **tags** coerentes com o `estilo` informado (alfaiataria, básico chic, etc.), usando trechos de `style_rules` + produtos.

### ✅ Geração de sugestões com base no **catálogo disponível**

* O RAG recupera **documentos de produto** (um por SKU) contendo:

  * `Tamanhos disponíveis`, `Preço`, `Tags`, `Parceiro`, `Descrição`.
* Para **combinações**, as **regras de estilo** e as **tags** dos produtos guiam as sugestões (ex.: “saia arrumadinha + tricô jogadão; acessórios resolvedores”).
* Para **listagens**, o sistema filtra o `catalog.csv` (por categoria, marca, tamanhos, faixa de preço), com filtros extraídos por **LLM (NL→JSON)** ou heurística.

---

## Arquivos que devem estar juntos para pleno funcionamento da solução

> **Onde colocar**: no Colab, estes ficam em `/content`. Em projeto local, mantenha-os na raiz do repositório ou ajuste os caminhos conforme o seu script.

### Dados

* `rag_corpus.jsonl` — corpus unificado (FAQs do XLSX/PDF, **products**, **style\_rules**, **size\_rules**).
* `bm25_index.pkl` — índice BM25 (opcional; o código reconstrói se não existir).
* `catalog.csv` — catálogo (“SKU, marca, variação, tamanhos\_disponiveis, preco, quantidade\_disponivel, parceiro, tags”).
* `database_example.db` — **opcional** (usado como fallback para políticas por parceiro; não é obrigatório para este item).

> **Importante**: o sistema funciona **sem LLM** (define `use_llm=False`). A LLM é apenas para reescrever a resposta final/gerar filtros mais ricos.

---

## Como usar (exemplos mínimos)

### 1) Tamanhos usando perfil

```python
perfil = {"estilo": "básico chic", "medidas": {"busto_cm": 93, "cintura_cm": 78}}
rag_chat("Quais tamanhos de MB006005GG?", profile=perfil, use_llm=False)
```

**Entrega**: “Tamanhos disponíveis: PP,P,M,G,GG. … Dica por medidas: …”.

### 2) Combinações (catálogo + regras)

```python
rag_chat("O que combina com a Saia Alongadora?", use_llm=False)
```

**Entrega**: bullets com peças/acessórios coerentes com tags do catálogo e `style_rules`.

### 3) Listar catálogo com filtro em linguagem natural

```python
rag_chat("Liste todas as camisas disponíveis com tamanhos e preço.", use_llm=False)
```

**Entrega**: apenas itens classificados como “camisa” (em `variação`/`tags`) com grade e preço.

---

## Parâmetros principais (API)

```python
rag_chat(
  user_text: str,
  profile: dict | None = None,     # {"estilo": "...", "medidas": {...}}
  use_llm: bool = True,            # False = só RAG + formatadores
  llm_generate=None,               # função custom do seu LLM (se quiser)
  hf_model: str = "google/flan-t5-base",  # modelo HF padrão (opcional)
  top_k: int = 5,
  debug: bool = False
) -> str
```

* **`profile`**: ativa personalização por estilo/medidas.
* **`use_llm=False`**: ideal para validar RAG e ver exatamente o que veio do catálogo/corpus.
* **`llm_generate`**: injete sua função de LLM, se quiser reescrever no “tom da marca”.

---

## Observações & próximos passos

* Se o corpus crescer, considere **embeddings + reranking** (BM25 como 1º estágio).
* Ajuste o **prompt** da LLM ao tom da marca e limite de contexto do modelo escolhido.
* Para itens multimarcas/lojas, garanta que o `catalog.csv` traga sempre **SKU/variação/tamanhos/preço/tags** atualizados.

---