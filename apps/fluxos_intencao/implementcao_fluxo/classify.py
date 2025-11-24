from fastapi import FastAPI, Request, HTTPException
from transformers import pipeline, AutoConfig
import os
import re

app = FastAPI(title="Local HF-like Inference API")

MODEL_ID = "everfelps/Intention-classifier-Artefato-SPR2"

# Se o repo for privado, defina um token por variável de ambiente:
#   setx HUGGINGFACE_HUB_TOKEN "hf_xxx..."
HF_TOKEN = os.getenv("HUGGINGFACE_HUB_TOKEN") or os.getenv("HF_TOKEN")

classifier = None
ID2LABEL = None

def _normalize_label(raw_label: str) -> str:
    """
    Converte 'LABEL_7' -> 'intencao_compra' usando ID2LABEL.
    Se já vier 'intencao_compra', só normaliza espaços/caixa.
    """
    if not raw_label:
        return raw_label

    # tenta pegar número do 'LABEL_#'
    m = re.match(r"^LABEL_(\d+)$", raw_label.strip())
    if m and ID2LABEL:
        idx = m.group(1)
        # id2label pode vir com chaves como strings ("7") ou ints (7)
        if idx in ID2LABEL:
            return ID2LABEL[idx]
        if idx.isdigit() and int(idx) in ID2LABEL:
            return ID2LABEL[int(idx)]

    # caso não seja LABEL_#, retorna o label como veio (normalizado)
    return raw_label.strip().lower()

def _normalize_output(outputs):
    """
    Normaliza o retorno do pipeline para SEMPRE devolver lista de dicts
    e com 'label' já traduzido (nada de LABEL_#).
    """
    if isinstance(outputs, dict):
        outputs = [outputs]

    norm = []
    for o in outputs:
        label = o.get("label")
        score = float(o.get("score", 0.0))
        norm.append({"label": _normalize_label(label), "score": score})
    return norm

@app.on_event("startup")
def load_model():
    global classifier, ID2LABEL
    # Carrega config para obter id2label/label2id
    cfg = AutoConfig.from_pretrained(MODEL_ID, token=HF_TOKEN)
    # cfg.id2label pode ser {0: "xxx", 1: "yyy"} ou {"0":"xxx", "1":"yyy"}
    # Vamos padronizar para aceitar ambos os formatos:
    if isinstance(cfg.id2label, dict):
        ID2LABEL = { (str(k) if not isinstance(k, str) else k): v for k, v in cfg.id2label.items() }
        # também com chaves int para garantir
        for k, v in cfg.id2label.items():
            try:
                ID2LABEL[int(k)] = v
            except Exception:
                pass
    else:
        ID2LABEL = None

    classifier = pipeline(
        "text-classification",
        model=MODEL_ID,
        token=HF_TOKEN,             # se sua versão do transformers for antiga e reclamar, troque por use_auth_token=HF_TOKEN
        device=-1,                  # CPU
        return_all_scores=False
    )
    print("Modelo carregado. Labels:", ID2LABEL)

@app.get("/health")
def health():
    return {"status": "ok", "loaded": classifier is not None, "model": MODEL_ID}

@app.post("/models/everfelps/Intention-classifier-Artefato-SPR2")
async def infer(request: Request):
    if classifier is None:
        raise HTTPException(503, "Modelo ainda não carregado.")

    body = await request.json()
    text = body.get("inputs", "")
    if not text:
        raise HTTPException(400, "Campo 'inputs' é obrigatório.")

    # permite opcionalmente ver todas as classes (igual HF: return_all_scores=True)
    return_all = body.get("return_all_scores", False)

    if return_all:
        clf_all = pipeline(
            "text-classification",
            model=MODEL_ID,
            token=HF_TOKEN,
            device=-1,
            return_all_scores=True
        )
        outputs = clf_all(text)
        # normaliza a estrutura [[{label, score}, ...]] -> traduzi labels internas
        if isinstance(outputs, list) and outputs and isinstance(outputs[0], list):
            translated = []
            for item in outputs[0]:
                translated.append({"label": _normalize_label(item["label"]), "score": float(item["score"])})
            return [translated]
        return outputs

    outputs = classifier(text)
    return _normalize_output(outputs)
