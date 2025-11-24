# text_generator.py
# Versão atualizada para carregar adapter (LoRA) do repo do Hugging Face
# Mantém os prints originais do seu log e adiciona detecção automática de adapter vs full weights
# Adicionado: FORCE_REDOWNLOAD env var e endpoint /reload para forçar reinstalação.

import os
import shutil
import traceback
from fastapi import FastAPI, Request, HTTPException
from transformers import pipeline, AutoTokenizer, AutoModelForCausalLM
import torch
from typing import Optional



from huggingface_hub import list_repo_files, snapshot_download

try:
    from peft import PeftModel
    _has_peft = True
except Exception:
    _has_peft = False

app = FastAPI(title="Curadobia Generator API")

# Repositório que contém o adapter (ou pesos completos, se houver)
MODEL_REPO = os.getenv("MODEL_REPO", "Dri262626/mistral_curadobia")
# Modelo base a ser usado caso o repo contenha apenas um adapter
BASE_MODEL_NAME = os.getenv("BASE_MODEL_NAME", "mistralai/Mistral-7B-Instruct-v0.3")

HF_TOKEN = os.getenv("HUGGINGFACE_HUB_TOKEN") or os.getenv("HF_TOKEN")
# Se TRUE, na startup força remoção do cache local e reinstalação do modelo
FORCE_REDOWNLOAD = os.getenv("FORCE_REDOWNLOAD", "true").lower() in ("1", "true", "yes")

generator = None
_tokenizer = None
_model = None

# local cache root (padrão do huggingface hub). Pode ser sobrescrito por HF_HOME
HF_CACHE_DIR = os.getenv("HF_HOME", os.path.expanduser("~/.cache/huggingface"))

def has_bitsandbytes() -> bool:
    try:
        import bitsandbytes  # noqa: F401
        return True
    except Exception:
        return False

def _clear_model_cache_for_repo(repo_id: str):
    """
    Tenta remover cache local relacionado ao repo para forçar re-download.
    Remove diretórios que começam com models--<owner>--<repo> e snapshots relacionados.
    """
    hub_dir = os.path.join(HF_CACHE_DIR, "hub")
    if not os.path.exists(hub_dir):
        print("Cache hub não encontrado em:", hub_dir)
        return

    removed = []
    for name in os.listdir(hub_dir):
        if name.startswith("models--") and repo_id.replace("/", "--") in name:
            path = os.path.join(hub_dir, name)
            try:
                print("Removendo cache:", path)
                shutil.rmtree(path)
                removed.append(path)
            except Exception as e:
                print("Falha ao remover cache", path, ":", e)
    if not removed:
        print("Nenhum cache específico do repo encontrado para remoção.")
    return removed

def download_snapshot(repo_id: str, token: Optional[str] = None, force: bool = False): 
    """
    Usa snapshot_download para garantir download controlado do repo.
    Quando force=True, usamos force_download=True para baixar de novo.
    Retorna o caminho local da snapshot.
    """
    kwargs = {"repo_id": repo_id, "trust_remote_code": True}
    if token:
        kwargs["token"] = token
    if force:
        kwargs["force_download"] = True
    print("Chamando snapshot_download com args:", {k: v for k, v in kwargs.items() if k != "token"})
    local = snapshot_download(**kwargs)
    print("Snapshot baixada em:", local)
    return local

def _load_model_impl(force_redownload: bool = False):
    """
    Implementação do carregamento (extraída para reuso).
    Se force_redownload=True: limpa cache e força snapshot_download.
    """
    global generator, _tokenizer, _model

    print("=== LOAD MODEL: repo=", MODEL_REPO, " force_redownload=", force_redownload, "===")
    print("HF token provided?:", bool(HF_TOKEN))

    try:
        cuda_available = torch.cuda.is_available()
        print("torch.cuda.is_available():", cuda_available)
        bnb_available = has_bitsandbytes()
        print("bitsandbytes available:", bnb_available)

        # token para API
        token = HF_TOKEN if HF_TOKEN else None

        print("Carregando tokenizer...")
        # Primeiro tenta carregar o tokenizer direto do repo (se existir)
        try:
            _tokenizer = AutoTokenizer.from_pretrained(
                MODEL_REPO, use_fast=True, trust_remote_code=True,
                use_auth_token=token,
            )
        except Exception as e:
            print("Tokenizer não encontrado no repo, tentando tokenizer do base model:", BASE_MODEL_NAME)
            _tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL_NAME, use_fast=True, trust_remote_code=True)

        # Se foi pedido forçar redownload, tente limpar cache e usar snapshot_download(force)
        if force_redownload:
            try:
                _clear_model_cache_for_repo(MODEL_REPO)
            except Exception as e:
                print("Aviso: falha ao limpar cache local:", e)

            try:
                print("Forçando download da snapshot do repo para garantir arquivos mais recentes...")
                download_snapshot(MODEL_REPO, token=token, force=True)
            except Exception as e:
                print("Aviso: falha ao baixar snapshot forçada:", e)

        # Listar arquivos no repo para detectar se há adapter
        try:
            repo_files = list_repo_files(MODEL_REPO, token=token)
        except Exception as e:
            print("Aviso: não foi possível listar arquivos do repo via huggingface_hub:", e)
            repo_files = []

        print("Arquivos no repo (amostra):", repo_files[:50])

        is_adapter = any("adapter" in f.lower() or "lora" in f.lower() for f in repo_files)
        has_full_weights = any(
            f.endswith(".safetensors") or f.endswith(".bin") or "pytorch_model" in f.lower()
            for f in repo_files
        ) and not is_adapter

        # Se bitsandbytes estiver disponível e quiser usar quantização 4-bit
        if bnb_available and cuda_available:
            try:
                from transformers import BitsAndBytesConfig
                bnb = BitsAndBytesConfig(
                    load_in_4bit=True,
                    bnb_4bit_compute_dtype=torch.float16,
                    bnb_4bit_use_double_quant=True,
                    bnb_4bit_quant_type="nf4",
                )
            except Exception as e:
                print("Erro ao criar BitsAndBytesConfig:", e)
                bnb = None
        else:
            bnb = None

        # Estratégia de carregamento baseada em detecção
        if is_adapter:
            print("Detectado adapter/LoRA no repositório.")
            if not _has_peft:
                raise RuntimeError("PEFT não está instalado. Rode: pip install peft")

            print("Usando adapter: vamos carregar o modelo base e aplicar o adapter via PEFT.")

            if bnb is not None:
                print("Usando BitsAndBytes 4-bit quantization + offload (se necessário).")
                _model = AutoModelForCausalLM.from_pretrained(
                    BASE_MODEL_NAME,
                    quantization_config=bnb,
                    device_map="auto",
                    trust_remote_code=True,
                    use_auth_token=token,
                )

            else:
                if cuda_available:
                    print("CUDA disponível mas bitsandbytes ausente. Carregando em FP16 (device_map='auto').")
                    _model = AutoModelForCausalLM.from_pretrained(
                        BASE_MODEL_NAME,
                        device_map="auto",
                        torch_dtype=torch.float16,
                        trust_remote_code=True,
                        use_auth_token=token,
                    )
                else:
                    print("Sem CUDA: carregando modelo base em CPU (pode ser lento e consumir muita RAM).")
                    _model = AutoModelForCausalLM.from_pretrained(
                        BASE_MODEL_NAME,
                        device_map={"": "cpu"},
                        trust_remote_code=True,
                        low_cpu_mem_usage=True,
                        use_auth_token=token,
                    )

            print("Aplicando adapter (PeftModel.from_pretrained)...")
            # se quiser forçar re-download do adapter, snapshot_download acima já ajudou.
            _model = PeftModel.from_pretrained(_model, MODEL_REPO, use_auth_token=token)
            print("Adapter aplicado com sucesso.")

        elif has_full_weights:
            print("Detectado pesos completos no repo — carregando diretamente do repo.")
            if bnb is not None:
                print("Usando BitsAndBytes 4-bit quantization + offload (se necessário).")
                _model = AutoModelForCausalLM.from_pretrained(
                    MODEL_REPO,
                    quantization_config=bnb,
                    device_map="auto",
                    trust_remote_code=True,
                    use_auth_token=token,
                )
            else:
                if cuda_available:
                    print("CUDA disponível. Carregando em FP16 (device_map='auto').")
                    _model = AutoModelForCausalLM.from_pretrained(
                        MODEL_REPO,
                        device_map="auto",
                        torch_dtype=torch.float16,
                        trust_remote_code=True,
                        use_auth_token=token,
                    )
                else:
                    print("Sem CUDA: carregando modelo em CPU (pode ser lento e consumir muita RAM).")
                    _model = AutoModelForCausalLM.from_pretrained(
                        MODEL_REPO,
                        device_map={"": "cpu"},
                        trust_remote_code=True,
                        low_cpu_mem_usage=True,
                        use_auth_token=token,
                    )

        else:
            raise RuntimeError("Não encontrei pesos completos nem adapter identificável no repositório. Verifique os arquivos no Hugging Face Hub.")

        # NÃO passe `device=` aqui — o modelo já está com device_map gerenciado
        generator = pipeline("text-generation", model=_model, tokenizer=_tokenizer, trust_remote_code=True)

        print("Modelo carregado com sucesso:", MODEL_REPO)

    except Exception as e:
        print("Erro ao carregar modelo:", e)
        traceback.print_exc()
        generator = None
        _tokenizer = None
        _model = None
        raise

@app.on_event("startup")
def load_model_startup():
    # Na inicialização, respeitamos a variável FORCE_REDOWNLOAD
    try:
        _load_model_impl(force_redownload=FORCE_REDOWNLOAD)
    except Exception as e:
        print("Erro ao carregar modelo na startup:", e)
        # não re-raise para não quebrar o processo inteiro (opcional, depende da sua preferência)

@app.get("/health")
def health():
    return {"status": "ok", "loaded": generator is not None, "model": MODEL_REPO}

@app.post("/reload")
async def reload_model(request: Request):
    """
    Endpoint para recarregar o modelo em runtime.
    JSON body: {"force": true/false} -> se true, força remoção de cache + snapshot_download(force)
    """
    global generator, _tokenizer, _model
    body = await request.json()
    force = bool(body.get("force", False))
    print(f"Recebido /reload request (force={force})")

    try:
        # Tentar descarregar modelo atual (soltar variáveis e cache de GPU)
        try:
            if _model is not None:
                print("Tentando liberar o modelo atual da memória...")
                # tenta liberar memória – se estiver em CUDA, manda para CPU e deleta
                try:
                    _model.to("cpu")
                except Exception:
                    pass
                del _model
        except Exception as e:
            print("Aviso ao liberar modelo atual:", e)

        generator = None
        _tokenizer = None
        _model = None

        _load_model_impl(force_redownload=force)
        return {"status": "ok", "loaded": generator is not None, "force": force}
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Falha ao recarregar modelo: {e}")

@app.post("/generate")
async def generate(request: Request):
    if generator is None:
        raise HTTPException(status_code=503, detail="Modelo ainda não carregado.")

    body = await request.json()
    prompt = body.get("inputs") or body.get("prompt") or ""
    if not prompt:
        raise HTTPException(status_code=400, detail="Campo 'inputs' (ou 'prompt') é obrigatório.")

    params = body.get("parameters", {})
    max_new_tokens = params.get("max_new_tokens", params.get("max_length", 150))
    do_sample = params.get("do_sample", True)
    temperature = params.get("temperature", 0.7)
    top_p = params.get("top_p", 0.9)
    num_return_sequences = params.get("num_return_sequences", 1)

    try:
        outputs = generator(
            prompt,
            max_new_tokens=max_new_tokens,
            do_sample=do_sample,
            temperature=temperature,
            top_p=top_p,
            return_full_text=False,
            num_return_sequences=num_return_sequences
        )
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Erro durante geração: {e}")

    texts = []
    if isinstance(outputs, list):
        for item in outputs:
            if isinstance(item, dict):
                texts.append(item.get("generated_text") or item.get("text") or "")
            else:
                texts.append(str(item))
    elif isinstance(outputs, dict):
        texts.append(outputs.get("generated_text") or outputs.get("text") or "")
    else:
        texts.append(str(outputs))

    print({"outputs": texts})
    return {"outputs": texts}
