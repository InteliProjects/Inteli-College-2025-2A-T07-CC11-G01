from fastapi import FastAPI, Body
from pydantic import BaseModel
from typing import Any, List, Optional, Union
import random

app = FastAPI(title="Mock HF Inference API", version="1.0")

# Intenções possíveis (copiadas do seu YAML)
INTENT_LABELS = [
    "cumprimento",
    "duvida_compra",
    "encerramento",
    "feedback_positivo",
    "intencao_compra",
    "intencao_irrelevante",
    "pedido_midia",
    "pedido_parceria",
    "pedido_sugestao",
    "reclamacao",
]

class HFInputs(BaseModel):
    inputs: Union[str, List[str], Any]

@app.post("/models/curadobia/intent-mock")
async def infer(inputs: HFInputs = Body(...)):
    # Escolhe uma label aleatória
    label = random.choice(INTENT_LABELS)
    # Gera um score "qualquer"
    score = round(random.uniform(0.5, 1.0), 4)
    # Responde no formato comum das pipelines do HF
    return [{"label": label, "score": score}]
