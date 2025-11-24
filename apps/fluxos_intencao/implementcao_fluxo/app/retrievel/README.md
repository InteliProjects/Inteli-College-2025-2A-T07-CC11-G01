# Sistema RAG para B.IA - Curadobia Chatbot

## Visão Geral

Este sistema RAG (Retrieval-Augmented Generation) foi implementado para fornecer respostas contextuais inteligentes ao chatbot B.IA da Curadobia. O sistema utiliza o algoritmo BM25 para busca textual eficiente e integra múltiplas fontes de dados.

## Arquitetura

### Componentes Principais

1. **BM25Okapi**: Implementação do algoritmo BM25 para busca textual
2. **Retrieve()**: Função principal que recebe mensagem e slots e retorna contexto
3. **Sistema de Indexação**: Constrói e mantém índices dos documentos
4. **Formatadores Contextuais**: Formatam respostas por tipo de intenção

### Fontes de Dados

O sistema integra as seguintes fontes:

- **rag_corpus.jsonl**: Corpus principal de FAQs e documentos
- **curadobia_faqs.jsonl**: FAQs específicas da Curadobia
- **politicas_extra.json**: Políticas adicionais da empresa  
- **catalog.csv**: Catálogo de produtos
- **database_example.db**: Base de dados com políticas dos parceiros

## Como Funciona

### 1. Inicialização

```python
from app.retrieval.rag import initialize_rag
initialize_rag()  # Constrói índices se necessário
```

### 2. Uso no Chatbot

O sistema é chamado automaticamente quando o fluxo do chatbot executa:

- `consultar_base`: Para políticas, FAQs, informações gerais
- `consultar_catalogo`: Para informações de produtos

```python
contexto = Retrieve(mensagem_usuario, info_slots)
```

### 3. Detecção de Intenções

O sistema detecta automaticamente o tipo de consulta:

- **policy**: Perguntas sobre trocas, devoluções, prazos
- **sizes**: Perguntas sobre tamanhos, modelagem
- **combination**: Sugestões de looks, combinações
- **faq**: Perguntas gerais

### 4. Formatação Contextual

Cada tipo de intenção tem um formatador específico que:

- Extrai informações relevantes (prazos, SKUs, etc.)
- Busca dados complementares no BD
- Formata a resposta de modo adequado ao LLM

## Integração com o Chatbot

### No arquivo `chatbot.py`:

```python
from app.retrieval.rag import Retrieve

# Quando acao == 'consultar_base' ou 'consultar_catalogo'
contexto = Retrieve(mensagem, info_slots)
```

### Formato dos Slots

Os slots coletados pelo chatbot são passados para enriquecer o contexto:

```python
info_slots = {
    "produto": "camisa branca",
    "tamanho": "M",
    "busto_cm": 95
}
```

## Personalização por Perfil

O sistema pode receber informações de perfil do usuário:

```python
profile = {
    "medidas": {"busto_cm": 95, "cintura_cm": 75},
    "estilo": "casual"  
}
```

Essas informações são usadas para:

- Melhorar a recuperação de documentos relevantes
- Personalizar sugestões de tamanho
- Dar dicas baseadas nas medidas

## Vantagens do Sistema

1. **Busca Inteligente**: BM25 oferece busca textual robusta
2. **Múltiplas Fontes**: Integra FAQs, políticas, catálogo e BD
3. **Formatação Específica**: Respostas adequadas por tipo de pergunta
4. **Fácil Manutenção**: Novos documentos podem ser adicionados facilmente
5. **Performance**: Índices são persistidos para inicialização rápida

## Adicionando Novos Conteúdos

### FAQs
Adicione ao arquivo `curadobia_faqs.jsonl`:

```json
{"id": "novo-faq-1", "text": "Pergunta: ...\nResposta: ...", "metadata": {"source": "faq", "doc_type": "faq", "language": "pt-BR"}}
```

### Políticas
Adicione ao arquivo `politicas_extra.json`:

```json
{
    "id": "nova-politica-1",
    "text": "Conteúdo da política...",
    "metadata": {"source": "politicas", "doc_type": "policy", "language": "pt-BR"}
}
```

Após adicionar novos conteúdos, delete o arquivo `bm25_index.pkl` para forçar a reconstrução do índice.

## Testando o Sistema

```python
# Teste básico
from app.retrieval.rag import Retrieve
resultado = Retrieve("Qual o período de troca?")
print(resultado)

# Teste com slots
slots = {"produto": "camisa", "tamanho": "M"}
resultado = Retrieve("Quais tamanhos disponíveis?", slots)
print(resultado)
```

## Troubleshooting

### Problemas Comuns

1. **Erro "Arquivo não encontrado"**: Verifique se todos os arquivos estão em `rag_data/`
2. **Índice desatualizado**: Delete `bm25_index.pkl` para reconstruir
3. **Respostas irrelevantes**: Adicione mais FAQs específicas ao corpus
4. **Performance lenta**: Índice será construído apenas na primeira execução

### Logs

O sistema emite logs informativos:
- ✅ Sistema RAG inicializado com sucesso
- [AVISO] Falha ao carregar índice BM25
- [AVISO] Não conseguiu salvar índice

## Estrutura de Arquivos

```
app/retrieval/
├── rag.py                 # Implementação principal
└── rag_data/             
    ├── rag_corpus.jsonl   # Corpus original
    ├── curadobia_faqs.jsonl # FAQs específicas  
    ├── politicas_extra.json # Políticas extras
    ├── catalog.csv        # Catálogo produtos
    ├── database_example.db # BD parceiros
    └── bm25_index.pkl     # Índice (gerado)
```