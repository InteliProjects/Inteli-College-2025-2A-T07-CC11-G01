# ============================================================
# RAG System para B.IA - Curadobia Chatbot
# Sistema robusto com múltiplas opções de busca offline
# ============================================================

import os
import re
import json
import csv
import math
import pickle
import sqlite3
import numpy as np
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from collections import Counter
import hashlib

# Importações opcionais para diferentes sistemas de busca
try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except ImportError:
    print("⚠️  scikit-learn não disponível.")
    SKLEARN_AVAILABLE = False

try:
    import faiss
    FAISS_AVAILABLE = True
except ImportError:
    print("⚠️  FAISS não disponível.")
    FAISS_AVAILABLE = False
    faiss = None

try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    print("⚠️  sentence-transformers não disponível.")
    SENTENCE_TRANSFORMERS_AVAILABLE = False
    SentenceTransformer = None

# Configuração dos paths
HERE = Path(__file__).resolve().parent
RAG_DATA_PATH = HERE / "rag_data"
BM25_INDEX_PATH = RAG_DATA_PATH / "bm25_index.pkl"
SEMANTIC_INDEX_PATH = RAG_DATA_PATH / "semantic_index.pkl"
HYBRID_INDEX_PATH = RAG_DATA_PATH / "hybrid_index.pkl"
CORPUS_PATH = HERE.parent.parent / "rag_corpus_curadobia_completo.jsonl"
CATALOG_CSV = RAG_DATA_PATH / "catalog.csv"
CATALOG_REAL_CSV = RAG_DATA_PATH / "catalog_real.csv"
DB_PATH = RAG_DATA_PATH / "database_example.db"
POLITICAS_EXTRA_PATH = RAG_DATA_PATH / "politicas_extra.json"
CURADOBIA_FAQS_PATH = RAG_DATA_PATH / "curadobia_faqs.jsonl"
PRODUTOS_REAIS_PATH = RAG_DATA_PATH / "produtos_reais.jsonl"

# Configurações do sistema - escolhe automaticamente o melhor disponível
RETRIEVAL_METHOD = "hybrid"  # "bm25", "semantic", "hybrid"
print(f"🔧 Sistema RAG configurado para usar método: {RETRIEVAL_METHOD}")

# ============================================================
# Sistema de Classificação Inteligente de Perguntas
# ============================================================

def classify_question_type(query: str) -> List[str]:
    """Classifica o tipo de pergunta para filtrar documentos relevantes."""
    query_lower = query.lower()
    types = []
    
    # Keywords para cada tipo de documento
    payment_keywords = ["pagamento", "pagar", "forma", "cartão", "pix", "boleto", "débito", "crédito", "parcelamento", "prazo"]
    shipping_keywords = ["entrega", "envio", "frete", "prazo", "correio", "transportadora", "cep", "região"]
    exchange_keywords = ["troca", "devolução", "devolver", "trocar", "defeito", "problema", "reembolso", "garantia"]
    contact_keywords = ["contato", "telefone", "email", "whatsapp", "atendimento", "suporte", "horário", "falar"]
    fabric_keywords = ["tecido", "material", "algodão", "poliéster", "viscose", "elastano", "composição", "cuidado", "lavar"]
    product_keywords = ["produto", "item", "peça", "roupa", "blusa", "calça", "vestido", "cor", "tamanho", "preço", "disponível"]
    
    # Verifica cada categoria
    if any(word in query_lower for word in payment_keywords):
        types.append("policy/payment")
    if any(word in query_lower for word in shipping_keywords):
        types.append("policy/shipping")
    if any(word in query_lower for word in exchange_keywords):
        types.append("policy/exchange")
    if any(word in query_lower for word in contact_keywords):
        types.append("support/contact")
    if any(word in query_lower for word in fabric_keywords):
        types.append("guide/fabric")
    if any(word in query_lower for word in product_keywords):
        types.append("catalog/product")
    
    # Se não identificou tipo específico, considera geral
    if not types:
        types = ["faq/general", "catalog/product"]  # Default para FAQ e produtos
    
    return types

def filter_documents_by_type(documents: List[Dict], allowed_types: List[str]) -> List[Dict]:
    """Filtra documentos pelos tipos permitidos com correspondência flexível."""
    if not allowed_types:
        return documents
    
    filtered = []
    for doc in documents:
        doc_type = doc.get("type", "")
        
        # Verifica correspondência exata ou parcial
        for allowed_type in allowed_types:
            if allowed_type in doc_type or doc_type.startswith(allowed_type.split('/')[0]):
                filtered.append(doc)
                break  # Evita duplicatas
    
    return filtered

def format_intelligent_result(docs: List[Dict], query_types: List[str]) -> str:
    """Formata resultado baseado no tipo de pergunta."""
    if not docs:
        return "Desculpe, não encontrei informações específicas sobre sua pergunta."
    
    # Agrupa documentos por tipo
    docs_by_type = {}
    for doc in docs:
        doc_type = doc.get("type", "other")
        if doc_type not in docs_by_type:
            docs_by_type[doc_type] = []
        docs_by_type[doc_type].append(doc)
    
    result_parts = []
    
    # Ordena tipos para exibição lógica
    type_order = ["policy/payment", "policy/shipping", "policy/exchange", "support/contact", "guide/fabric", "faq/general", "catalog/product"]
    
    for doc_type in type_order:
        if doc_type in docs_by_type:
            type_docs = docs_by_type[doc_type][:3]  # Máximo 3 por tipo
            
            if doc_type.startswith("policy/"):
                result_parts.append("📋 **Política:**")
            elif doc_type.startswith("support/"):
                result_parts.append("📞 **Contato:**")
            elif doc_type.startswith("guide/"):
                result_parts.append("📚 **Guia:**")
            elif doc_type.startswith("faq/"):
                result_parts.append("❓ **FAQ:**")
            elif doc_type.startswith("catalog/"):
                result_parts.append("🛍️ **Produtos:**")
            
            for doc in type_docs:
                content = doc.get("content", "")
                if len(content) > 300:
                    content = content[:300] + "..."
                result_parts.append(f"• {content}")
            
            result_parts.append("")  # Linha em branco entre tipos
    
    return "\n".join(result_parts).strip()

# ============================================================
# Sistema BM25 Melhorado (sempre funciona offline)
# ============================================================

def _tokenize_portuguese(text: str) -> List[str]:
    """Tokenização avançada para português com normalização."""
    text = text.lower()
    # Remove pontuação mas mantém acentos e números
    text = re.sub(r"[^\wáàâãéèêíïóôõöúçñ0-9\s]+", " ", text, flags=re.UNICODE)
    # Remove espaços extras
    text = re.sub(r"\s+", " ", text).strip()
    
    # Normaliza algumas palavras comuns
    replacements = {
        "devolução": "devolver troca",
        "política": "regra prazo",
        "tamanho": "tam size medida",
        "produto": "item peça roupa",
        "combinar": "matching look estilo"
    }
    
    for original, expanded in replacements.items():
        if original in text:
            text = text.replace(original, f"{original} {expanded}")
    
    return [t for t in text.split() if len(t) > 1]

class BM25Enhanced:
    """BM25 melhorado com features extras para português."""
    
    def __init__(self, k1: float = 1.2, b: float = 0.75):
        self.k1 = k1
        self.b = b
        self.documents = []
        self.doc_frequencies = []
        self.idf_values = {}
        self.doc_lengths = []
        self.avg_doc_length = 0.0
        
    def build_index(self, texts: List[str]):
        """Constrói índice BM25 a partir dos textos."""
        print(f"Construindo índice BM25 melhorado para {len(texts)} documentos...")
        
        # Tokeniza todos os documentos
        self.documents = [_tokenize_portuguese(text) for text in texts]
        
        # Calcula frequências e estatísticas
        all_words = set()
        self.doc_lengths = [len(doc) for doc in self.documents]
        self.avg_doc_length = sum(self.doc_lengths) / len(self.doc_lengths) if self.doc_lengths else 0
        
        # Conta frequências por documento
        self.doc_frequencies = []
        for doc in self.documents:
            freq_dict = Counter(doc)
            self.doc_frequencies.append(freq_dict)
            all_words.update(freq_dict.keys())
        
        # Calcula IDF para cada palavra
        N = len(self.documents)
        for word in all_words:
            df = sum(1 for doc_freq in self.doc_frequencies if word in doc_freq)
            self.idf_values[word] = math.log((N - df + 0.5) / (df + 0.5) + 1.0)
        
        print(f"✅ Índice BM25 criado: {len(all_words)} termos únicos")
    
    def search(self, query: str, top_k: int = 5) -> List[Tuple[int, float]]:
        """Busca documentos usando BM25."""
        query_tokens = _tokenize_portuguese(query)
        
        scores = []
        for i, doc_freq in enumerate(self.doc_frequencies):
            score = 0.0
            doc_length = self.doc_lengths[i]
            
            for token in query_tokens:
                if token in doc_freq and token in self.idf_values:
                    tf = doc_freq[token]
                    idf = self.idf_values[token]
                    
                    # Fórmula BM25
                    numerator = tf * (self.k1 + 1)
                    denominator = tf + self.k1 * (1 - self.b + self.b * doc_length / self.avg_doc_length)
                    score += idf * (numerator / denominator)
            
            scores.append((i, score))
        
        # Ordena por score e retorna top_k
        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:top_k]

# ============================================================
# Sistema de Embeddings Simples (sem dependências externas)
# ============================================================

class SimpleSemanticRetriever:
    """Sistema semântico simples usando hash e n-gramas."""
    
    def __init__(self):
        self.documents = []
        self.doc_vectors = []
        self.vocabulary = {}
        
    def _extract_features(self, text: str) -> Dict[str, float]:
        """Extrai features semânticas simples do texto."""
        tokens = _tokenize_portuguese(text)
        features = {}
        
        # Unigrams
        for token in tokens:
            features[f"1g_{token}"] = features.get(f"1g_{token}", 0) + 1
        
        # Bigrams
        for i in range(len(tokens) - 1):
            bigram = f"{tokens[i]}_{tokens[i+1]}"
            features[f"2g_{bigram}"] = features.get(f"2g_{bigram}", 0) + 1
        
        # Trigrams
        for i in range(len(tokens) - 2):
            trigram = f"{tokens[i]}_{tokens[i+1]}_{tokens[i+2]}"
            features[f"3g_{trigram}"] = features.get(f"3g_{trigram}", 0) + 1
        
        # Features semânticas específicas
        semantic_patterns = {
            "intent_policy": ["troca", "devol", "prazo", "política", "regra"],
            "intent_size": ["tamanho", "tam", "medida", "veste", "serve"],
            "intent_combination": ["combina", "look", "estilo", "usar", "compõe"],
            "intent_product": ["produto", "item", "peça", "roupa", "blusa"],
            "sentiment_question": ["como", "qual", "onde", "quando", "por"],
            "sentiment_request": ["quero", "preciso", "gostaria", "busco"]
        }
        
        for pattern_name, keywords in semantic_patterns.items():
            count = sum(1 for keyword in keywords if keyword in text.lower())
            if count > 0:
                features[pattern_name] = count
        
        return features
    
    def build_index(self, texts: List[str]):
        """Constrói índice semântico."""
        print(f"Construindo índice semântico para {len(texts)} documentos...")
        
        self.documents = texts
        all_features = []
        
        # Extrai features de todos os documentos
        for text in texts:
            features = self._extract_features(text)
            all_features.append(features)
        
        # Constrói vocabulário global
        all_terms = set()
        for features in all_features:
            all_terms.update(features.keys())
        
        self.vocabulary = {term: i for i, term in enumerate(sorted(all_terms))}
        
        # Converte para vetores densos
        self.doc_vectors = []
        for features in all_features:
            vector = [0.0] * len(self.vocabulary)
            for term, count in features.items():
                if term in self.vocabulary:
                    vector[self.vocabulary[term]] = count
            
            # Normaliza o vetor
            norm = math.sqrt(sum(x*x for x in vector))
            if norm > 0:
                vector = [x/norm for x in vector]
            
            self.doc_vectors.append(vector)
        
        print(f"✅ Índice semântico criado: {len(self.vocabulary)} features")
    
    def search(self, query: str, top_k: int = 5) -> List[Tuple[int, float]]:
        """Busca usando similaridade de cosseno."""
        query_features = self._extract_features(query)
        query_vector = [0.0] * len(self.vocabulary)
        
        for term, count in query_features.items():
            if term in self.vocabulary:
                query_vector[self.vocabulary[term]] = count
        
        # Normaliza query vector
        norm = math.sqrt(sum(x*x for x in query_vector))
        if norm > 0:
            query_vector = [x/norm for x in query_vector]
        
        # Calcula similaridade com todos os documentos
        similarities = []
        for i, doc_vector in enumerate(self.doc_vectors):
            similarity = sum(q*d for q, d in zip(query_vector, doc_vector))
            similarities.append((i, similarity))
        
        # Ordena e retorna top_k
        similarities.sort(key=lambda x: x[1], reverse=True)
        return similarities[:top_k]

# ============================================================
# Sistema Híbrido (BM25 + Semântico)
# ============================================================

class HybridRetriever:
    """Combina BM25 e busca semântica para melhores resultados."""
    
    def __init__(self, bm25_weight: float = 0.7, semantic_weight: float = 0.3):
        self.bm25 = BM25Enhanced()
        self.semantic = SimpleSemanticRetriever()
        self.bm25_weight = bm25_weight
        self.semantic_weight = semantic_weight
        self.docs = []
        
    def build_index(self, docs: List[Dict[str, Any]]):
        """Constrói ambos os índices."""
        print(f"Construindo índice híbrido para {len(docs)} documentos...")
        
        self.docs = docs
        texts = [doc["text"] for doc in docs]
        
        # Constrói ambos os índices
        self.bm25.build_index(texts)
        self.semantic.build_index(texts)
        
        print(f"✅ Índice híbrido criado com sucesso")
    
    def search(self, query: str, top_k: int = 5) -> List[Tuple[Dict[str, Any], float]]:
        """Busca híbrida combinando BM25 e semântica."""
        # Busca com BM25
        bm25_results = self.bm25.search(query, top_k * 2)
        
        # Busca semântica
        semantic_results = self.semantic.search(query, top_k * 2)
        
        # Combina resultados
        combined_scores = {}
        
        # Adiciona scores BM25 normalizados
        max_bm25_score = max([score for _, score in bm25_results]) if bm25_results else 1.0
        for idx, score in bm25_results:
            normalized_score = score / max_bm25_score if max_bm25_score > 0 else 0
            combined_scores[idx] = combined_scores.get(idx, 0) + self.bm25_weight * normalized_score
        
        # Adiciona scores semânticos normalizados
        max_semantic_score = max([score for _, score in semantic_results]) if semantic_results else 1.0
        for idx, score in semantic_results:
            normalized_score = score / max_semantic_score if max_semantic_score > 0 else 0
            combined_scores[idx] = combined_scores.get(idx, 0) + self.semantic_weight * normalized_score
        
        # Ordena por score final
        final_results = sorted(combined_scores.items(), key=lambda x: x[1], reverse=True)[:top_k]
        
        # Retorna documentos com scores
        return [(self.docs[idx], score) for idx, score in final_results]
    
    def save_index(self):
        """Salva índice híbrido."""
        try:
            RAG_DATA_PATH.mkdir(exist_ok=True)
            
            with open(HYBRID_INDEX_PATH, "wb") as f:
                pickle.dump({
                    "bm25": self.bm25,
                    "semantic": self.semantic,
                    "docs": self.docs,
                    "bm25_weight": self.bm25_weight,
                    "semantic_weight": self.semantic_weight
                }, f)
                
            print("✅ Índice híbrido salvo com sucesso")
            
        except Exception as e:
            print(f"⚠️  Erro ao salvar índice híbrido: {e}")
    
    def load_index(self) -> bool:
        """Carrega índice híbrido."""
        try:
            if not HYBRID_INDEX_PATH.exists():
                return False
                
            with open(HYBRID_INDEX_PATH, "rb") as f:
                data = pickle.load(f)
                self.bm25 = data["bm25"]
                self.semantic = data["semantic"]
                self.docs = data["docs"]
                self.bm25_weight = data.get("bm25_weight", 0.7)
                self.semantic_weight = data.get("semantic_weight", 0.3)
                
            print(f"✅ Índice híbrido carregado: {len(self.docs)} documentos")
            return True
            
        except Exception as e:
            print(f"⚠️  Erro ao carregar índice híbrido: {e}")
            return False

# Instância global do retriever
_retriever = None

def _get_retriever():
    """Obtém instância global do retriever baseado no método configurado."""
    global _retriever
    if _retriever is None:
        if RETRIEVAL_METHOD == "hybrid":
            print("🔧 Usando sistema híbrido (BM25 + Semântico)")
            _retriever = HybridRetriever()
        elif RETRIEVAL_METHOD == "bm25":
            print("🔧 Usando sistema BM25 melhorado")
            _retriever = BM25Enhanced()
        elif RETRIEVAL_METHOD == "semantic":
            print("🔧 Usando sistema semântico simples")
            _retriever = SimpleSemanticRetriever()
        else:
            print("🔧 Método desconhecido, usando híbrido como fallback")
            _retriever = HybridRetriever()
    return _retriever

# ============================================================
# Data Loading and Indexing
# ============================================================

def _ensure_minimal_files():
    """Garante que arquivos mínimos existem para funcionamento."""
    if not CORPUS_PATH.exists():
        # Se não existe o corpus principal, cria um mínimo
        mini_docs = [
            {
                "id": "faq-sample-1",
                "text": "Pergunta: Posso devolver?\nResposta: Sim, aceitamos devolução dentro do prazo previsto pela política do parceiro responsável pela peça.",
                "metadata": {"source": "faq_xlsx", "doc_type": "faq", "language": "pt-BR"}
            },
            {
                "id": "contato-base",
                "text": "Para dúvidas sobre trocas e devoluções, entre em contato pelo WhatsApp (11) 97231-7025 ou e-mail sac.curadobia@gmail.com",
                "metadata": {"source": "contato", "doc_type": "contact_info", "language": "pt-BR"}
            }
        ]
        with open(CORPUS_PATH, "w", encoding="utf-8") as f:
            for d in mini_docs:
                f.write(json.dumps(d, ensure_ascii=False) + "\n")
    
    if not CATALOG_CSV.exists():
        # Cria catálogo mínimo
        with open(CATALOG_CSV, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["SKU","marca","variacao","tamanhos_disponiveis","preco","quantidade_disponivel","parceiro","tags"])
            w.writerow(["SAMPLE001","SampleBrand","Peça de Exemplo","P,M,G",99.90,5,"Sample Store","exemplo,teste"])

def _load_corpus() -> List[Dict[str, Any]]:
    """Carrega o corpus completo do arquivo JSONL."""
    if not CORPUS_PATH.exists():
        _ensure_minimal_files()
    
    docs = []
    with open(CORPUS_PATH, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                doc = json.loads(line)
                # Padroniza campo de texto
                if "content" in doc and "text" not in doc:
                    doc["text"] = doc["content"]
                docs.append(doc)
    
    # Adiciona documentos das políticas extras se existirem
    if POLITICAS_EXTRA_PATH.exists():
        with open(POLITICAS_EXTRA_PATH, "r", encoding="utf-8") as f:
            extra_docs = json.load(f)
            for doc in extra_docs:
                if "content" in doc and "text" not in doc:
                    doc["text"] = doc["content"]
                docs.append(doc)
    
    # Adiciona FAQs específicos da Curadobia se existirem
    if CURADOBIA_FAQS_PATH.exists():
        with open(CURADOBIA_FAQS_PATH, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    doc = json.loads(line)
                    if "content" in doc and "text" not in doc:
                        doc["text"] = doc["content"]
                    docs.append(doc)
    
    # Adiciona produtos reais se existirem
    if PRODUTOS_REAIS_PATH.exists():
        with open(PRODUTOS_REAIS_PATH, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    doc = json.loads(line)
                    if "content" in doc and "text" not in doc:
                        doc["text"] = doc["content"]
                    docs.append(doc)
    
    return docs

def _load_catalog() -> Tuple[set, Dict[str, Dict]]:
    """Carrega catálogo de produtos do CSV."""
    skus, info = set(), {}
    
    # Prioriza catalog_real.csv se existir
    catalog_file = CATALOG_REAL_CSV if CATALOG_REAL_CSV.exists() else CATALOG_CSV
    
    if not catalog_file.exists():
        _ensure_minimal_files()
        catalog_file = CATALOG_CSV
        
    with open(catalog_file, newline="", encoding="utf-8") as f:
        rdr = csv.DictReader(f)
        for row in rdr:
            sku = (row.get("SKU") or "").strip()
            if sku:
                skus.add(sku)
                info[sku] = row
    return skus, info

def _read_partner_policies() -> List[Tuple[str, str]]:
    """Lê políticas dos parceiros do banco de dados."""
    if not DB_PATH.exists():
        return []
        
    try:
        con = sqlite3.connect(str(DB_PATH))
        cur = con.cursor()
        rows = cur.execute("SELECT nome, politica_devolucao FROM Parceiros").fetchall()
        con.close()
        
        out = []
        for nome, pol in rows:
            if pol and pol.strip():
                out.append((nome, pol.strip()))
        return out
    except Exception as e:
        print(f"[AVISO] Não foi possível ler políticas do DB: {e}")
        return []

def _load_or_build_index():
    """Carrega ou constrói o índice baseado no método escolhido."""
    retriever = _get_retriever()
    
    # Tenta carregar índice existente
    if hasattr(retriever, 'load_index') and retriever.load_index():
        return retriever, getattr(retriever, 'docs', [])
    
    # Se não conseguiu carregar, reconstrói
    print(f"Construindo novo índice {RETRIEVAL_METHOD}...")
    docs = _load_corpus()
    
    if not docs:
        print("⚠️  Nenhum documento encontrado no corpus!")
        return retriever, []
    
    # Constrói índice
    retriever.build_index(docs)
    
    # Salva para próximas utilizações se possível
    if hasattr(retriever, 'save_index'):
        retriever.save_index()
    
    return retriever, docs

# ============================================================
# Retrieval Functions
# ============================================================

def _retrieve(query: str, top_k: int = 5) -> List[Tuple[Dict[str, Any], float]]:
    """Realiza busca usando o método configurado."""
    retriever, docs = _load_or_build_index()
    
    if not docs:
        return []
    
    try:
        # Para sistemas simples que retornam índices
        if isinstance(retriever, (BM25Enhanced, SimpleSemanticRetriever)):
            results = retriever.search(query, top_k=top_k)
            # Converte índices para documentos
            return [(docs[idx], score) for idx, score in results if idx < len(docs)]
        else:
            # Para sistemas que já retornam documentos
            results = retriever.search(query, top_k=top_k)
            return results
    except Exception as e:
        print(f"⚠️  Erro na busca {RETRIEVAL_METHOD}: {e}")
        return []

# ============================================================
# Intent Detection and Context Formatting
# ============================================================

def _detect_intent(text: str) -> str:
    """Detecta a intenção da query para formatação específica."""
    t = text.lower()
    if any(k in t for k in ["troca", "devolu", "devolver", "prazo", "política", "politica"]):
        return "policy"
    if any(k in t for k in ["combina", "combinar", "look", "compõe", "compor", "usar com"]):
        return "combination"  
    if any(k in t for k in ["tamanho", "tamanhos", "serve", "veste", "medida", "pp", " m ", " g ", " gg"]):
        return "sizes"
    return "faq"

def _extract_sku(text: str, known_skus: set) -> Optional[str]:
    """Extrai SKU da mensagem se houver."""
    candidates = re.findall(r"[A-Z0-9][A-Z0-9\-_]{2,}", text.upper())
    for c in candidates:
        if c in known_skus:
            return c
    return None

def _format_policy(answer_text: str, passages: List) -> str:
    """Formata respostas sobre políticas."""
    # Tenta extrair prazos do texto
    m = re.findall(r"\b(\d{1,2})\s*dias\b", answer_text.lower())
    if m:
        uniq = sorted({int(x) for x in m})
        return f"Encontrei prazos mencionados: {', '.join(map(str, uniq))} dias.\nSe puder, informe o SKU/parceiro para confirmar exatamente."
    
    # Se não encontrou, busca do BD
    pairs = _read_partner_policies()
    if pairs:
        bullets = "\n".join([f"- {n}: {p}" for n, p in pairs])
        return "Política de trocas/devoluções (por parceiro):\n" + bullets
    
    return answer_text

def _format_sizes(answer_text: str, sku: Optional[str], profile: Optional[Dict]) -> str:
    """Formata respostas sobre tamanhos."""
    # Procura por padrão "Tamanhos disponíveis:" no texto
    m = re.search(r"(?i)(tamanhos disponíveis\s*:\s*)(.*?)(?:\n|$)", answer_text)
    if m:
        tamanhos = m.group(2).strip()
    else:
        # Procura por qualquer menção a tamanhos na resposta
        tamanhos_match = re.search(r"[PT]\s*[,\s]*[MG]|T[135]|[0-9]{2}", answer_text)
        if tamanhos_match:
            # Extrai uma linha que contenha informação sobre tamanhos
            lines = answer_text.split('\n')
            for line in lines:
                if 'tamanho' in line.lower() or re.search(r'[PMG]|T[135]', line):
                    tamanhos = line.strip()
                    break
            else:
                tamanhos = "Consulte o produto específico"
        else:
            return "Para confirmar a grade de tamanhos, me diga o SKU ou o nome completo da peça."
    
    dica = ""
    if profile:
        med = profile.get("medidas") or {}
        if med:
            busto = med.get("busto_cm")
            cintura = med.get("cintura_cm")
            if busto or cintura:
                dica = ("\n\nDica por medidas:" +
                        (f" busto {busto}cm;" if busto else "") +
                        (f" cintura {cintura}cm;" if cintura else "") +
                        " modelagem ampla veste mais solto; para caimento justo, considere um tamanho abaixo.")
    
    sku_line = f"\nSKU: {sku}" if sku else ""
    return f"Grade disponível: {tamanhos}.{sku_line}{dica}"

def _format_combination(answer_text: str) -> str:
    """Formata respostas sobre combinações."""
    lines = [l.strip() for l in answer_text.splitlines() if l.strip()]
    bullets = lines[:4]
    bullets = [("- " + b) for b in bullets]
    return "Algumas combinações que funcionam bem:\n" + "\n".join(bullets)

def _format_faq(answer_text: str) -> str:
    """Formata respostas de FAQ."""
    if "Pergunta:" in answer_text and "Resposta:" in answer_text:
        return answer_text.split("Resposta:", 1)[1].strip()
    return answer_text

def _format_sources(passages: List) -> str:
    """Formata fontes dos documentos recuperados."""
    items = []
    for p, _score in passages[:2]:
        meta = p.get("metadata", {})
        items.append(f"{meta.get('source')}/{meta.get('doc_type')}")
    return ("\n\n_Fonte_: " + ", ".join(items)) if items else ""

# ============================================================
# Main RAG Functions
# ============================================================

def _base_answer(user_text: str, profile: Optional[Dict] = None, top_k: int = 5) -> Dict[str, Any]:
    """Gera resposta base usando RAG."""
    # Carrega catálogo para detectar SKU
    KNOWN_SKUS, _sku_info = _load_catalog()
    sku = _extract_sku(user_text, KNOWN_SKUS)
    
    # Anexa perfil na query para melhor recuperação
    profile_hint = ""
    if profile:
        med = profile.get("medidas") or {}
        estilo = profile.get("estilo") or ""
        med_txt = ", ".join([f"{k}={v}" for k, v in med.items()]) if med else ""
        profile_hint = f" | perfil: estilo={estilo} medidas=({med_txt})"
    
    full_query = f"{user_text}{profile_hint}"
    
    # Retrieval
    passages = _retrieve(full_query, top_k=top_k)
    
    # Resposta base = melhor passagem
    answer_text = passages[0][0]["text"] if passages else "Não encontrei algo relevante."
    intent = _detect_intent(user_text)
    
    # Formatação por intenção
    if intent == "policy":
        formatted = _format_policy(answer_text, passages)
    elif intent == "sizes":
        formatted = _format_sizes(answer_text, sku, profile)
    elif intent == "combination":
        formatted = _format_combination(answer_text)
    else:
        formatted = _format_faq(answer_text)
    
    return {
        "intent": intent,
        "sku": sku,
        "formatted": formatted,
        "passages": passages,
        "sources": _format_sources(passages)
    }

def Retrieve(message: str, slots: Dict[str, Any] = None) -> str:
    """
    Função principal de recuperação inteligente para o chatbot.
    
    Args:
        message: Mensagem do usuário
        slots: Slots coletados do diálogo (info_slots do chatbot)
    
    Returns:
        String formatada com contexto relevante para o LLM
    """
    if slots is None:
        slots = {}
    
    print(f"🤖 RAG recebeu pergunta: {message}")
    
    # Busca inteligente de documentos
    relevant_docs = search_docs(message, top_k=5)
    
    if not relevant_docs:
        return "Não encontrei informações específicas sobre sua pergunta. Entre em contato conosco para mais ajuda."
    
    # Classifica tipos da pergunta para formatação
    question_types = classify_question_type(message)
    
    # Formata resposta de acordo com os tipos identificados
    formatted_result = format_intelligent_result(relevant_docs, question_types)
    
    # Adiciona informações de contexto dos slots se relevantes
    context_parts = [formatted_result]
    
    if slots:
        slots_info = []
        for key, value in slots.items():
            if value:
                slots_info.append(f"{key}: {value}")
        
        if slots_info:
            context_parts.append(f"\n📝 **Informações do usuário:** {', '.join(slots_info)}")
    
    # Adiciona fontes para rastreabilidade
    sources = []
    for i, doc in enumerate(relevant_docs[:3]):
        doc_id = doc.get("id", f"doc_{i}")
        doc_type = doc.get("type", "documento")
        sources.append(f"[{doc_id}] {doc_type}")
    
    if sources:
        context_parts.append(f"\n🔗 **Fontes:** {', '.join(sources)}")
    
    result = "\n".join(context_parts)
    print(f"✅ RAG retornou resposta formatada de {len(relevant_docs)} documentos")
    
    return result

def search_docs(query: str, top_k: int = 5) -> List[Dict[str, Any]]:
    """
    Busca inteligente de documentos com classificação de tipo de pergunta.
    
    Args:
        query: Query de busca
        top_k: Número de resultados
    
    Returns:
        Lista de documentos relevantes filtrados por tipo
    """
    # Classifica o tipo da pergunta
    question_types = classify_question_type(query)
    print(f"🔍 Pergunta classificada como: {question_types}")
    
    # Busca inicial com mais resultados para filtrar
    passages = _retrieve(query, top_k=top_k * 3)
    
    # Converte para formato padrão
    docs = []
    for doc, score in passages:
        docs.append({
            "id": doc["id"],
            "title": doc.get("title", ""),
            "content": doc["text"],
            "type": doc.get("type", ""),
            "metadata": doc.get("metadata", {}),
            "score": float(score)
        })
    
    # Filtra por tipo relevante
    filtered_docs = filter_documents_by_type(docs, question_types)
    
    # Se não encontrou documentos do tipo correto, usa busca geral com score mínimo
    if not filtered_docs:
        print("⚠️ Nenhum documento do tipo correto encontrado, usando busca geral")
        # Filtra por score mínimo para evitar respostas irrelevantes
        filtered_docs = [doc for doc in docs if doc["score"] > 0.3]
    
    # Retorna apenas os top_k melhores
    result_docs = filtered_docs[:top_k]
    
    print(f"📊 Retornando {len(result_docs)} documentos relevantes")
    return result_docs

# ============================================================
# Initialization
# ============================================================

def initialize_rag():
    """Inicializa o sistema RAG, construindo índices se necessário."""
    try:
        _load_or_build_index()
        print("✅ Sistema RAG inicializado com sucesso.")
        return True
    except Exception as e:
        print(f"❌ Erro ao inicializar sistema RAG: {e}")
        return False

# Auto-inicialização
if __name__ == "__main__":
    initialize_rag()
    
    # Teste simples
    result = Retrieve("Qual o período de troca?")
    print("Teste RAG:")
    print(result)
else:
    # Inicializa quando importado
    initialize_rag()