from pathlib import Path
import json
import re
import sqlite3
import numpy as np
import os
from typing import List, Tuple, Dict, Any

from sentence_transformers import SentenceTransformer, util
import faiss

USE_FAISS = True
HERE = Path(__file__).resolve().parent
CORPUS_PATH = HERE / "rag_corpus.jsonl"
DB_PATH = HERE / "database_example.db"
EMB_PATH = HERE / "embeddings.npy"
IDS_PATH = HERE / "ids.json"
FAISS_INDEX_PATH = HERE / "faiss.index"

# ------------------ Configuração do modelo de embeddings ------------------
EMBED_MODEL_NAME = "all-MiniLM-L6-v2"  # modelo leve e rápido
_model: SentenceTransformer | None = None

def get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer(EMBED_MODEL_NAME)
    return _model

# ------------------ Utilitários de texto  ---------------

def _tokenize(text: str):
    text = text.lower()
    text = re.sub(r"[^\wáàâãéèêíïóôõöúçñ]+", " ", text, flags=re.UNICODE)
    return [t for t in text.split() if t]

# ------------------ Construção / carregamento do vector store ------------------

def _load_corpus() -> List[Dict[str, Any]]:
    if not CORPUS_PATH.exists():
        raise FileNotFoundError(f"Corpus não encontrado: {CORPUS_PATH}")
    docs = []
    with open(CORPUS_PATH, "r", encoding="utf-8") as f:
        for line in f:
            docs.append(json.loads(line))
    return docs


def build_vector_store(force_rebuild: bool = False):
    """Gera embeddings e index."""
    docs = _load_corpus()
    ids = [d["id"] for d in docs]

    if not force_rebuild and EMB_PATH.exists() and IDS_PATH.exists():
        print("Carregando embeddings persistidos...")
        embeddings = np.load(EMB_PATH)
        with open(IDS_PATH, "r", encoding="utf-8") as f:
            saved_ids = json.load(f)
        if saved_ids == ids and embeddings.shape[0] == len(ids):
            print("Embeddings carregados e consistentes com o corpus.")
            # tentar carregar índice FAISS se existir
            if USE_FAISS and FAISS_INDEX_PATH.exists():
                idx = faiss.read_index(str(FAISS_INDEX_PATH))
                return docs, embeddings, idx
            return docs, embeddings, None
        else:
            print("Persistência desatualizada — reconstruindo embeddings...")

    print("Construindo embeddings com", EMBED_MODEL_NAME)
    model = get_model()
    texts = [d["text"] for d in docs]
    embeddings = model.encode(texts, show_progress_bar=True, convert_to_numpy=True, normalize_embeddings=True)

    np.save(EMB_PATH, embeddings)
    with open(IDS_PATH, "w", encoding="utf-8") as f:
        json.dump(ids, f, ensure_ascii=False)

    # construir FAISS (opcional)
    if USE_FAISS:
        dim = embeddings.shape[1]
        index = faiss.IndexFlatIP(dim)  # usando Inner Product com embeddings normalizados -> equivalente a cosine
        index.add(embeddings)
        faiss.write_index(index, str(FAISS_INDEX_PATH))
        return docs, embeddings, index

    return docs, embeddings, None

# ------------------ Retrieval: busca por similaridade e reranking -------------

def _faiss_search(index, query_emb: np.ndarray, top_k: int) -> List[Tuple[int, float]]:
    # query_emb: (d,)
    q = np.asarray([query_emb]).astype('float32')
    D, I = index.search(q, top_k)
    # D: scores (inner product), I: indices
    return [(int(idx), float(score)) for idx, score in zip(I[0], D[0]) if idx != -1]


def _brute_search(embeddings: np.ndarray, query_emb: np.ndarray, top_k: int) -> List[Tuple[int, float]]:
    # embeddings: (n, d), query_emb: (d,)
    # embeddings e query_emb já estão normalizados na construção
    sims = embeddings.dot(query_emb)
    idxs = np.argsort(-sims)[:top_k]
    return [(int(i), float(sims[i])) for i in idxs]


def retrieve(query: str, top_k: int =5, force_rebuild: bool=False):
    """Retorna lista de (doc, score) similar ao rag_demo.retrieve
    - Não usa pickle.
    - Faz fallback para SQLite como antes (usado na síntese)
    """
    docs, embeddings, index = build_vector_store(force_rebuild=force_rebuild)
    model = get_model()
    q_with_profile = query  # espaço para inserir hint de perfil se necessário
    q_emb = model.encode(q_with_profile, convert_to_numpy=True, normalize_embeddings=True)

    if index is not None:
        hits = _faiss_search(index, q_emb, top_k)
    else:
        hits = _brute_search(embeddings, q_emb, top_k)

    out = []
    for idx, score in hits:
        doc = docs[idx]
        out.append((doc, score))
    return out

# ------------------ Funções de leitura de políticas  ----------

def read_partner_policies_from_db():
    if not DB_PATH.exists():
        return []
    try:
        con = sqlite3.connect(str(DB_PATH))
        cur = con.cursor()
        rows = cur.execute("SELECT nome, politica_devolucao FROM Parceiros").fetchall()
        con.close()
        out = []
        for nome, pol in rows:
            pol = (pol or "").strip()
            if pol:
                out.append((nome, pol))
        return out
    except Exception as e:
        print(f"[Aviso] Não foi possível ler políticas do DB: {e}")
        return []


def extract_durations(text: str):
    return re.findall(r"\b(\d{1,2})\s*dias\b", text.lower())


def synthesize_exchange_policy(query: str, passages):
    durations = []
    snippets = []
    for doc, _ in passages:
        t = doc["text"]
        if any(k in t.lower() for k in ("troca", "devolu", "prazo")):
            ds = extract_durations(t)
            if ds:
                durations.extend(ds)
                snippets.append(t[:220].strip().replace("\n", " "))
    if durations:
        uniq = sorted(set(durations), key=lambda x: int(x))
        return f"Encontrei prazos mencionados: {', '.join(uniq)} dias (conforme os trechos recuperados). Recomendo conferir o parceiro / SKU específico."

    pairs = read_partner_policies_from_db()
    if pairs:
        bullets = [f"- {nome}: {pol}" for nome, pol in pairs]
        return "Política de trocas/devoluções (por parceiro):\n" + "\n".join(bullets) + "\n\nDica: para um SKU específico, confirme o parceiro no catálogo e aplique a regra correspondente."

    if passages:
        return passages[0][0]["text"]
    return "Não encontrei uma política de troca clara. Informe o SKU ou parceiro para eu verificar."


def synthesize_answer(query: str, passages):
    q = query.lower()

    # Troca / Devolução / Prazo
    if any(k in q for k in ("troca", "devolu", "prazo")):
        return synthesize_exchange_policy(query, passages)

    # Tamanhos
    if "tamanho" in q or "tamanhos" in q:
        for doc, _ in passages:
            for line in doc["text"].splitlines():
                if line.lower().startswith("tamanhos disponíveis"):
                    return line
        return "Para sugerir tamanhos, me diga o SKU ou o nome da peça."

    # Combinação
    if "combina" in q or "combinar" in q or "compõe" in q:
        hint = []
        for doc, _ in passages:
            if doc["metadata"].get("doc_type") in ("style_rules", "product"):
                hint.append(doc["text"])
        if hint:
            return "Sugestões de combinação:\n- " + "\n- ".join([h.splitlines()[0] for h in hint[:4]])

    # Fallback
    if passages:
        return passages[0][0]["text"]
    return "Não encontrei algo relevante."

# ------------------ Função pública similar ao demo original ------------------

def run_query(query: str, profile: dict | None = None, top_k: int =5):
    profile_hint = ""
    if profile:
        medidas = profile.get("medidas") or {}
        estilo = profile.get("estilo") or ""
        medidas_txt = ", ".join([f"{k}={v}" for k,v in medidas.items()]) if medidas else ""
        profile_hint = f" | perfil: estilo={estilo} medidas=({medidas_txt})"
    full_query = f"{query}{profile_hint}"
    passages = retrieve(full_query, top_k=top_k)
    answer = synthesize_answer(query, passages)
    return {
        "query": query,
        "profile_hint": profile_hint,
        "passages": [{"id":p[0]["id"], "meta":p[0]["metadata"], "preview": p[0]["text"][:300]} for p in passages],
        "answer": answer
    }

# ------------------ CLI simples para testes ---------------------------------
if __name__ == "__main__":
    print("RAG (embeddings) demo ready. Type your question (Ctrl+C to exit).\n")
    try:
        # build once (rápido quando embeddings já persistidos)
        build_vector_store()
        while True:
            q = input("\n> ")
            out = run_query(q, profile=None)
            print("\n--- ANSWER ---")
            print(out["answer"])
            print("\n--- PASSAGES ---")
            for p in out["passages"]:
                print(f"- {p['id']} :: {p['meta']} :: {p['preview'][:120]}")
    except KeyboardInterrupt:
        pass
