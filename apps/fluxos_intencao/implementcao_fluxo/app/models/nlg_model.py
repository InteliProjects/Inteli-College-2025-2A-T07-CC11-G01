import httpx

HF_API_URL = "http://127.0.0.1:9001/generate"  # Ajuste se o endpoint mudar
headers = {"Content-Type": "application/json"}

async def gerar_texto(prompt: str) -> str:
    """
    Envia um prompt para o endpoint de geração de texto e retorna apenas o texto gerado.
    """
    payload = {
        "inputs": prompt,
        "parameters": {
            "max_new_tokens": 180,
            "temperature": 0.7,
            "top_p": 0.9,
            "do_sample": True,
            "stop": ["<|END|>", "[END]"]    # Para quando encontrar estas sequências

        }
    }

    async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(HF_API_URL, headers=headers, json=payload)
            print("Status:", response.status_code)
            print("Resposta bruta:", response.text)
            response.raise_for_status()
            data = response.json()
            print(data)

    # 1. Formato: [{"generated_text": "..."}]
    if isinstance(data, list) and data and "generated_text" in data[0]:
        return data[0]["generated_text"]

    # 2. Formato: {"generated_text": "..."}
    if isinstance(data, dict) and "generated_text" in data:
        return data["generated_text"]

    # 3. Formato: {"outputs": ["true"]} ou similar
    if isinstance(data, dict) and "outputs" in data:
        return data  # retorna dict completo p/ quem chamou

    # 4. Formato inesperado
    return {"error": "Formato de resposta inesperado", "raw": data}
