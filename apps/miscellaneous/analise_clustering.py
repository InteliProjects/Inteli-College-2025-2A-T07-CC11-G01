# dar um pip install pandas numpy scikit-learn hdbscan umap-learn sentence-transformers matplotlib

import pandas as pd
import numpy as np
import re, ast, os
from pathlib import Path

from sentence_transformers import SentenceTransformer
from sklearn.preprocessing import normalize
from sklearn.decomposition import PCA
import umap
import hdbscan

from sklearn.feature_extraction.text import TfidfVectorizer
import matplotlib.pyplot as plt

# ========= 1) Leitura e preparação =========
print("🔄 [10%] Iniciando leitura e preparação dos dados...")
path = "./combinned_clean.csv"
df = pd.read_csv(path)

def parse_tokens(val):
    if pd.isna(val): return []
    s = str(val)
    if s.startswith('[') and s.endswith(']'):
        try:
            lst = ast.literal_eval(s)
            return [str(x) for x in lst]
        except Exception:
            pass
    return re.findall(r"\w+", s, flags=re.UNICODE)

texts = []
for _, row in df.iterrows():
    if "tokens_lematizados" in df.columns and pd.notna(row.get("tokens_lematizados")):
        toks = parse_tokens(row["tokens_lematizados"])
        base = " ".join(toks)
    elif "text_limpo" in df.columns and pd.notna(row.get("text_limpo")):
        base = str(row["text_limpo"])
    elif "texto_limpo" in df.columns and pd.notna(row.get("texto_limpo")):
        base = str(row["texto_limpo"])
    else:
        base = str(row.get("text", ""))
    texts.append(base.strip())

df["texto_semantico"] = texts
df = df[df["texto_semantico"].str.len()>0].reset_index(drop=True)
print("✅ [20%] Pré-processamento concluído. Total de textos:", len(df))

# ========= 2) Embeddings =========
print("🔄 [30%] Gerando embeddings semânticos com Sentence-BERT...")
model = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
emb = model.encode(df["texto_semantico"].tolist(), batch_size=256, show_progress_bar=True, normalize_embeddings=True)
print("✅ [45%] Embeddings gerados com sucesso. Shape:", emb.shape)

# ========= 3) Redução para visualização e densidade =========
print("🔄 [55%] Reduzindo dimensionalidade com UMAP...")
umap_2d = umap.UMAP(n_neighbors=30, min_dist=0.0, metric="cosine", random_state=42)
X_2d = umap_2d.fit_transform(emb)

umap_hd = umap.UMAP(n_neighbors=30, n_components=15, min_dist=0.0, metric="cosine", random_state=42)
X_hd = umap_hd.fit_transform(emb)
print("✅ [65%] Redução concluída.")

# ========= 4) Clusterização (HDBSCAN) =========
print("🔄 [70%] Executando clusterização com HDBSCAN...")
clusterer = hdbscan.HDBSCAN(min_cluster_size=25, min_samples=5, metric='euclidean')
labels = clusterer.fit_predict(X_hd)
df["cluster_id"] = labels
print("✅ [80%] Clusterização concluída. Clusters encontrados:", len(set(labels)))

# ========= 5) Rotulagem automática dos clusters (c-TF-IDF) =========
print("🔄 [85%] Gerando rótulos automáticos com c-TF-IDF...")
def ctfdif_labels(texts, labels, topk=8):
    docs = []
    ids = sorted([c for c in np.unique(labels) if c!=-1])
    for c in ids:
        docs.append(" ".join([t for t,lab in zip(texts, labels) if lab==c]))
    vect = TfidfVectorizer(min_df=2, ngram_range=(1,2))
    X = vect.fit_transform(docs)
    terms = np.array(vect.get_feature_names_out())
    top_terms = {}
    for i,c in enumerate(ids):
        row = X[i].toarray().ravel()
        idx = row.argsort()[::-1][:topk]
        top_terms[c] = terms[idx].tolist()
    return top_terms

top_terms = ctfdif_labels(df["texto_semantico"].tolist(), labels, topk=10)
print("✅ [90%] Rótulos automáticos gerados.")

intent_col = next((c for c in df.columns if c.lower().startswith("inten")), None)

def build_label(c):
    kws = top_terms.get(c, [])
    base = "_".join(kws[:3]).replace(" ", "_")
    if intent_col is not None:
        sub = df[df.cluster_id==c]
        if len(sub):
            pref = str(sub[intent_col].mode().iloc[0]).strip().lower().replace(" ", "_")
            if pref:
                return f"{pref}_{base}"
    return base

df["cluster_label_sugerido"] = df["cluster_id"].apply(lambda c: "ruido" if c==-1 else build_label(c))

# ========= 6) Resumo por cluster =========
print("🔄 [92%] Criando resumo dos clusters...")
def cluster_summary():
    rows=[]
    ids = sorted([c for c in np.unique(labels)])
    for c in ids:
        sub = df[df.cluster_id==c]
        size = len(sub)
        maj,share = None,None
        if intent_col is not None and size>0:
            vc = sub[intent_col].value_counts(dropna=False)
            maj,share = vc.index[0], round(100*vc.iloc[0]/size,1)
        kws = top_terms.get(c, []) if c!=-1 else []
        rows.append({
            "cluster_id": c,
            "tamanho": size,
            "intencao_predominante": maj,
            "perc_intencao_predominante": share,
            "label_sugerido": ("ruido" if c==-1 else build_label(c)),
            "top_palavras": ", ".join(kws[:8]),
        })
    return pd.DataFrame(rows).sort_values("tamanho", ascending=False)

resumo = cluster_summary()
print("✅ [95%] Resumo de clusters pronto.")
print(resumo.head(20).to_string(index=False))

# ========= 7) Visualização =========
print("🔄 [97%] Salvando visualização em 2D...")
plt.figure(figsize=(8,6))
uniq = sorted(np.unique(labels))
for c in uniq:
    mask = labels==c
    plt.scatter(X_2d[mask,0], X_2d[mask,1], s=8, label=f"C{c}")
plt.legend(title="Cluster", bbox_to_anchor=(1.02,1), loc="upper left")
plt.title("Clusters semânticos (Sentence-BERT + UMAP + HDBSCAN)")
plt.tight_layout()
plt.savefig("clusters_umap.png", dpi=150)

# ========= 8) Export =========
print("🔄 [99%] Exportando resultados finais...")
cols = ["cluster_id", "cluster_label_sugerido", "texto_semantico"]
if intent_col: cols.append(intent_col)
if "text" in df.columns: cols.append("text")
df[cols].to_csv("semantic_clusters.csv", index=False)
print("🎉 [100%] Pipeline concluído com sucesso!")
print("Arquivos salvos: semantic_clusters.csv, clusters_umap.png")
