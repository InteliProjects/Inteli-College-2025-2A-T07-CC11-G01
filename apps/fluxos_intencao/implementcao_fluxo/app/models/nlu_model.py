# app/models/nlu_model.py
import re
import httpx
from app.config import HF_API_URL, HF_TOKEN

headers = {"Authorization": f"Bearer {HF_TOKEN}"}

# Mapeamento id2label do seu modelo
ID2LABEL = {
    "0": "cumprimento",
    "1": "encerramento",
    "2": "duvida_compra",
    "3": "pedido_sugestao",
    "4": "pedido_parceria",
    "5": "reclamacao",
    "6": "intencao_irrelevante",
    "7": "intencao_compra",
    "8": "elogio",
    "9": "duvida_troca",
    "10": "pedido_midia",
}

def _normalize_model_label(raw_label: str) -> str:
    """
    Converte 'LABEL_7' -> 'intencao_compra' usando ID2LABEL.
    Se já vier textual (ex. 'intencao_compra'), normaliza caixa/espaços.
    """
    if not raw_label:
        return "intencao_irrelevante"
    m = re.match(r"^LABEL_(\d+)$", raw_label.strip())
    if m:
        idx = m.group(1)
        return ID2LABEL.get(idx, "intencao_irrelevante")
    return raw_label.strip().lower()

async def classify_intent(message: str) -> str:
    """
    Classifica intenção via endpoint remoto (HF API) e aplica filtro de score.
    Retorna 'intencao_irrelevante' se o score for < 0.7 ou se ocorrer erro.
    """

    score_value = 0.7

    if not message:
        return "intencao_irrelevante"

    try:
        async with httpx.AsyncClient(timeout=60) as client:
            r = await client.post(HF_API_URL, headers=headers, json={"inputs": message})
            print("HF status:", r.status_code)
            print("HF body:", r.text)
            r.raise_for_status()
            data = r.json()
    except Exception as e:
        print("[NLU - endpoint] Erro ao chamar o classificador remoto:", e)
        return "intencao_irrelevante"

    # Formato esperado: [{"label": "LABEL_7", "score": 0.996}]
    if isinstance(data, list) and data and "label" in data[0]:
        first = data[0]
        score = first.get("score", 0)

        if score < score_value:
            print(f"[NLU - endpoint] Score baixo ({score}), retornando intencao_irrelevante.")
            return "intencao_irrelevante"

        raw_label = first.get("label")
        normalized = _normalize_model_label(raw_label)
        print(f"Intent normalizada: {normalized} (score={score:.3f})")
        return normalized

    # Caso venha em formato inesperado
    print("[NLU - endpoint] Formato inesperado retornado:", data)
    return "intencao_irrelevante"
