from fastapi import APIRouter
from fastapi.middleware.cors import CORSMiddleware

from app.schemas.request import UserMessage
from app.schemas.response import ChatbotResponse
from app.models.nlu_model import classify_intent
from app.models.nlg_model import gerar_texto
from app.core.flow_manager import get_flow_for_intent
from app.prompts.prompt_llm import build_prompt
from app.prompts.question_prompt import build_question
from app.retrievel.rag import Retrieve
from app.prompts.verify_question import verify_question
from app.prompts.verify_context_changes import verify_context_change
import json
import os
import shutil
from datetime import datetime
from typing import Optional

# ============================================================
# CONSTANTES E CONFIGURAÇÕES
# ============================================================

MAX_CONTEXT_MESSAGES = 10  # Número máximo de mensagens no contexto

PROMPT_TO_VERIFY_SLOTS = """
<s>[INST]
[CONTEXT]
Você é {APP_NOME}, assistente virtual da {ORG_NOME}. Seu papel é analisar apenas a mensagem atual do usuário e verificar o preenchimento literal dos slots obrigatórios do fluxo.

[REGRAS GERAIS]
1. Use apenas {message}. Não utilize histórico nem contexto externo.
2. Os slots obrigatórios são exatamente os listados em {required_slots}.
3. Um slot só é considerado preenchido se houver um valor literal ou menção exata na mensagem.
   - Não aceite inferências, generalizações ou descrições ambíguas.
   - Corrija erros de digitação leves, mas não adicione ou invente informações.
4. Se o valor não estiver presente ou for ambíguo, defina como null.
5. A flag deve ser true somente se todos os slots tiverem valor não-nulo. Caso contrário, false.
6. Todos os valores booleanos devem ser true/false (minúsculo). Ausências → null.
7. Responda sempre em português e retorne apenas o JSON, sem explicações.

[EXEMPLOS]
Entrada:
message = "Queria tirar uma dúvida sobre uma compra que fiz"
required_slots = ["tipo","descricao"]
Saída:
{{"info_slots":{{"tipo":null,"descricao":null}},"flag":false}}

Entrada:
message = "Quero devolver um produto com defeito. Pedido 12345"
required_slots = ["tipo","pedido"]
Saída:
{{"info_slots":{{"tipo":"devolução","pedido":"12345"}},"flag":true}}

Entrada:
message = "Há um problema com o pedido"
required_slots = ["tipo"]
Saída:
{{"info_slots":{{"tipo":null}},"flag":false}}

[FLUXO]
Intent: {intent}
Flow: {flow}
Slots obrigatórios: {required_slots}

[SAÍDA ESPERADA]
Retorne exatamente um JSON em **uma linha**, sem explicações, no formato:

{{"info_slots":{{<slot>:<valor_ou_null>, ...}},"flag":<true_ou_false>}}

Regras adicionais:
- JSON deve começar com {{ e terminar com }}.
- Nenhum texto, quebra de linha ou comentário fora do JSON.
- Se {required_slots} estiver vazio, retorne flag=false e info_slots={{}}.

[USUÁRIO]
{message}
[/INST]
"""

router = APIRouter()

# Caminho para o JSON com histórico
HISTORICO_PATH = os.path.join("app", "data", "historico.json")


# ============================================================
# FUNÇÕES AUXILIARES DE HISTÓRICO
# ============================================================

def _criar_backup_historico() -> Optional[str]:
    """
    Cria backup do histórico existente.
    
    Returns:
        str: Caminho do backup criado, ou None se falhou
    """
    if not os.path.exists(HISTORICO_PATH):
        return None
    
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = HISTORICO_PATH.replace(".json", f"_backup_{timestamp}.json")
        
        shutil.copy2(HISTORICO_PATH, backup_path)
        print(f"[INFO] Backup criado: {backup_path}")
        return backup_path
    
    except Exception as e:
        print(f"[ERRO] Falha ao criar backup: {e}")
        return None


def carregar_historico() -> dict:
    """
    Carrega histórico do JSON com validação e tratamento de erros.
    
    - Valida estrutura do JSON
    - Garante campos obrigatórios
    - Cria backup se detectar corrupção
    - Retorna dict vazio em caso de erro
    
    Returns:
        dict: Histórico carregado ou dict vazio
    """
    # Se arquivo não existe, retorna dict vazio
    if not os.path.exists(HISTORICO_PATH):
        print("[INFO] Arquivo de histórico não existe. Será criado na primeira mensagem.")
        return {}
    
    try:
        # Tenta carregar o JSON
        with open(HISTORICO_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        # Valida que é um dicionário
        if not isinstance(data, dict):
            print(f"[AVISO] Histórico inválido (não é dict). Criando backup e novo histórico.")
            _criar_backup_historico()
            return {}
        
        # Valida e corrige estrutura básica de cada usuário
        usuarios_validos = 0
        usuarios_corrigidos = 0
        
        for user_id, user_data in list(data.items()):
            # Se dados do usuário não são dict, remove
            if not isinstance(user_data, dict):
                print(f"[AVISO] Dados inválidos para usuário {user_id}. Removendo.")
                del data[user_id]
                continue
            
            # Garante campos obrigatórios
            campos_corrigidos = False
            
            if "mensagens" not in user_data or not isinstance(user_data["mensagens"], dict):
                user_data["mensagens"] = {}
                campos_corrigidos = True
            
            if "status" not in user_data:
                user_data["status"] = "Disponivel"
                campos_corrigidos = True
            
            if "first_doubt_counter" not in user_data:
                user_data["first_doubt_counter"] = 0
                campos_corrigidos = True
            
            if "actual_intent" not in user_data:
                user_data["actual_intent"] = None
                campos_corrigidos = True
            
            if "prox_acao" not in user_data:
                user_data["prox_acao"] = "identificar_intencao"
                campos_corrigidos = True
            
            if "acao" not in user_data:
                user_data["acao"] = ""
                campos_corrigidos = True
            
            # Valida estrutura de cada intenção nas mensagens
            for intent, intent_data in list(user_data["mensagens"].items()):
                if not isinstance(intent_data, dict):
                    print(f"[AVISO] Dados inválidos para intenção {intent} do usuário {user_id}. Removendo.")
                    del user_data["mensagens"][intent]
                    campos_corrigidos = True
                    continue
                
                # Garante campos obrigatórios da intenção
                if "qtde_msgs" not in intent_data:
                    intent_data["qtde_msgs"] = len(intent_data.get("mensagens", []))
                    campos_corrigidos = True
                
                if "mensagens" not in intent_data or not isinstance(intent_data["mensagens"], list):
                    intent_data["mensagens"] = []
                    campos_corrigidos = True
                
                if "respostas" not in intent_data or not isinstance(intent_data["respostas"], list):
                    intent_data["respostas"] = []
                    campos_corrigidos = True
                
                if "infos_coletadas" not in intent_data or not isinstance(intent_data["infos_coletadas"], dict):
                    intent_data["infos_coletadas"] = {}
                    campos_corrigidos = True
            
            usuarios_validos += 1
            if campos_corrigidos:
                usuarios_corrigidos += 1
        
        # Se houve correções, salva o histórico corrigido
        if usuarios_corrigidos > 0:
            print(f"[INFO] {usuarios_corrigidos} usuário(s) tiveram estrutura corrigida.")
            salvar_historico(data)
        
        print(f"[INFO] Histórico carregado: {usuarios_validos} usuário(s)")
        return data
    
    except json.JSONDecodeError as e:
        print(f"[ERRO] JSON corrompido: {e}. Criando backup e novo histórico.")
        _criar_backup_historico()
        return {}
    
    except Exception as e:
        print(f"[ERRO] Erro inesperado ao carregar histórico: {e}")
        _criar_backup_historico()
        return {}


def salvar_historico(data: dict) -> bool:
    """
    Salva histórico atualizado no JSON com segurança.
    
    Estratégia:
    1. Valida dados antes de salvar
    2. Salva em arquivo temporário
    3. Se sucesso, substitui o original
    4. Remove temporário se falhar
    
    Args:
        data: Dicionário com histórico completo
    
    Returns:
        bool: True se salvou com sucesso, False caso contrário
    """
    # Validação básica
    if not isinstance(data, dict):
        print("[ERRO] Dados inválidos para salvar (não é dict)")
        return False
    
    # Cria diretório se não existe
    os.makedirs(os.path.dirname(HISTORICO_PATH), exist_ok=True)
    
    temp_path = HISTORICO_PATH + ".tmp"
    
    try:
        # Salva em arquivo temporário primeiro
        with open(temp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
        
        # Valida que o arquivo temporário foi criado e é válido
        if not os.path.exists(temp_path):
            print("[ERRO] Arquivo temporário não foi criado")
            return False
        
        # Tenta carregar o arquivo temporário para validar JSON
        try:
            with open(temp_path, "r", encoding="utf-8") as f:
                json.load(f)
        except json.JSONDecodeError:
            print("[ERRO] JSON gerado é inválido")
            os.remove(temp_path)
            return False
        
        # Se tudo OK, substitui o original
        shutil.move(temp_path, HISTORICO_PATH)
        
        print(f"[INFO] Histórico salvo com sucesso: {len(data)} usuário(s)")
        return True
    
    except Exception as e:
        print(f"[ERRO] Falha ao salvar histórico: {e}")
        
        # Remove arquivo temporário se existir
        if os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except:
                pass
        
        return False


def validar_estrutura_historico(historico: dict) -> tuple:
    """
    Valida a estrutura completa do histórico e retorna erros encontrados.
    
    Args:
        historico: Dicionário do histórico a validar
    
    Returns:
        tuple: (is_valid: bool, errors: list[str])
    """
    erros = []
    
    if not isinstance(historico, dict):
        return False, ["Histórico não é um dicionário"]
    
    for user_id, user_data in historico.items():
        # Valida estrutura do usuário
        if not isinstance(user_data, dict):
            erros.append(f"Dados do usuário {user_id} não são dict")
            continue
        
        # Valida campos obrigatórios
        campos_obrigatorios = ["status", "mensagens", "first_doubt_counter", "actual_intent", "prox_acao", "acao"]
        for campo in campos_obrigatorios:
            if campo not in user_data:
                erros.append(f"Usuário {user_id}: falta campo '{campo}'")
        
        # Valida tipo dos campos
        if "status" in user_data and not isinstance(user_data["status"], str):
            erros.append(f"Usuário {user_id}: 'status' não é string")
        
        if "mensagens" in user_data:
            if not isinstance(user_data["mensagens"], dict):
                erros.append(f"Usuário {user_id}: 'mensagens' não é dict")
            else:
                # Valida cada intenção
                for intent, intent_data in user_data["mensagens"].items():
                    if not isinstance(intent_data, dict):
                        erros.append(f"Usuário {user_id}, intent {intent}: dados não são dict")
                        continue
                    
                    campos_intent = ["qtde_msgs", "mensagens", "respostas", "infos_coletadas"]
                    for campo in campos_intent:
                        if campo not in intent_data:
                            erros.append(f"Usuário {user_id}, intent {intent}: falta campo '{campo}'")
                    
                    # Valida tipos
                    if "qtde_msgs" in intent_data and not isinstance(intent_data["qtde_msgs"], int):
                        erros.append(f"Usuário {user_id}, intent {intent}: 'qtde_msgs' não é int")
                    
                    if "mensagens" in intent_data and not isinstance(intent_data["mensagens"], list):
                        erros.append(f"Usuário {user_id}, intent {intent}: 'mensagens' não é list")
                    
                    if "respostas" in intent_data and not isinstance(intent_data["respostas"], list):
                        erros.append(f"Usuário {user_id}, intent {intent}: 'respostas' não é list")
        
        if "first_doubt_counter" in user_data and not isinstance(user_data["first_doubt_counter"], int):
            erros.append(f"Usuário {user_id}: 'first_doubt_counter' não é int")
    
    return len(erros) == 0, erros


def diagnostico_historico(historico: dict) -> dict:
    """
    Gera diagnóstico completo do histórico.
    
    Args:
        historico: Dicionário do histórico
    
    Returns:
        dict: Estatísticas e informações sobre o histórico
    """
    diagnostico = {
        "total_usuarios": len(historico),
        "usuarios_por_status": {},
        "total_intencoes": 0,
        "intencoes_por_tipo": {},
        "total_mensagens": 0,
        "usuarios_detalhes": []
    }
    
    for user_id, user_data in historico.items():
        if not isinstance(user_data, dict):
            continue
        
        # Contabiliza status
        status = user_data.get("status", "Desconhecido")
        diagnostico["usuarios_por_status"][status] = diagnostico["usuarios_por_status"].get(status, 0) + 1
        
        # Detalhes do usuário
        user_info = {
            "user_id": user_id,
            "status": status,
            "actual_intent": user_data.get("actual_intent"),
            "num_intencoes": len(user_data.get("mensagens", {})),
            "total_msgs": 0
        }
        
        # Analisa mensagens
        mensagens = user_data.get("mensagens", {})
        if isinstance(mensagens, dict):
            for intent, intent_data in mensagens.items():
                diagnostico["total_intencoes"] += 1
                diagnostico["intencoes_por_tipo"][intent] = diagnostico["intencoes_por_tipo"].get(intent, 0) + 1
                
                if isinstance(intent_data, dict):
                    qtde_msgs = intent_data.get("qtde_msgs", 0)
                    diagnostico["total_mensagens"] += qtde_msgs
                    user_info["total_msgs"] += qtde_msgs
        
        diagnostico["usuarios_detalhes"].append(user_info)
    
    return diagnostico


def _garantir_intencao_no_historico(historico: dict, user_id: str, intent: str) -> None:
    """
    Garante que uma intenção existe no histórico do usuário.
    Se não existir, cria a estrutura inicial.
    
    Args:
        historico: Dicionário completo do histórico
        user_id: ID do usuário
        intent: Nome da intenção a garantir
    """
    # Garante que o usuário existe no histórico
    if user_id not in historico:
        historico[user_id] = {
            "status": "Disponivel",
            "mensagens": {},
            "first_doubt_counter": 0,
            "actual_intent": None,
            "acao": "",
            "prox_acao": "identificar_intencao"
        }
    
    # Garante que a intenção existe no histórico de mensagens do usuário
    if intent not in historico[user_id]["mensagens"]:
        historico[user_id]["mensagens"][intent] = {
            "qtde_msgs": 0,
            "mensagens": [],
            "respostas": [],
            "infos_coletadas": {}
        }


def _adicionar_mensagem_historico(historico: dict, user_id: str, intent: str, 
                                   mensagem: str, resposta: dict = None) -> None:
    """
    Adiciona uma mensagem e resposta ao histórico de forma consistente.
    
    Args:
        historico: Dicionário completo do histórico
        user_id: ID do usuário
        intent: Intenção atual
        mensagem: Mensagem do usuário a adicionar
        resposta: Resposta do bot (opcional, dict com chave 'resposta')
    """
    _garantir_intencao_no_historico(historico, user_id, intent)
    
    # Adiciona mensagem
    historico[user_id]["mensagens"][intent]["mensagens"].append(mensagem)
    historico[user_id]["mensagens"][intent]["qtde_msgs"] += 1
    
    # Adiciona resposta se fornecida
    if resposta is not None:
        historico[user_id]["mensagens"][intent]["respostas"].append(resposta)


def _atualizar_estado_usuario(historico: dict, user_id: str, intent: str, 
                               status: str, prox_acao: str, fluxo: dict = None) -> None:
    """
    Atualiza o estado global do usuário no histórico.
    
    Args:
        historico: Dicionário completo do histórico
        user_id: ID do usuário
        intent: Intenção atual
        status: Novo status (Disponivel, Aguardando_slots, etc)
        prox_acao: Próxima ação esperada
        fluxo: Dicionário do fluxo (opcional, para extrair acao_final)
    """
    _garantir_intencao_no_historico(historico, user_id, intent)
    
    historico[user_id]["status"] = status
    historico[user_id]["actual_intent"] = intent
    historico[user_id]["prox_acao"] = prox_acao
    print(f"[DEBUG] Estado atualizado - User: {user_id}, Intent: {intent}, Status: {status}, Prox: {prox_acao}")

    if fluxo:
        historico[user_id]["acao"] = fluxo.get("acao_final", "")


def _recuperar_contexto_mensagens(
        historico: dict,
        user_id: str,
        intent: str,
        max_messages: int = MAX_CONTEXT_MESSAGES
    ) -> str:
    """
    Recupera contexto de mensagens anteriores com janela deslizante.
    
    Args:
        historico: Dicionário completo do histórico
        user_id: ID do usuário
        intent: Intenção atual
        max_messages: Número máximo de mensagens a incluir
    
    Returns:
        str: Contexto formatado para o prompt
    """
    # Garante que a estrutura existe
    if user_id not in historico:
        return ""
    
    if intent not in historico[user_id]["mensagens"]:
        return ""
    
    mensagens = historico[user_id]["mensagens"][intent]["mensagens"]
    
    # Se não há mensagens, retorna vazio
    if not mensagens:
        return ""
    
    # Aplica janela deslizante (pega últimas N mensagens)
    mensagens_recentes = mensagens[-max_messages:] if len(mensagens) > max_messages else mensagens
    
    # Formata para o prompt
    contexto_formatado = "\n".join([
        f"  Usuario (turno {i+1}): {msg}"
        for i, msg in enumerate(mensagens_recentes)
    ])
    
    return f"""
        [HISTORICO DE MENSAGENS ANTERIORES]
        Total de mensagens: {len(mensagens)} | Mostrando: {len(mensagens_recentes)} mais recentes
        {contexto_formatado}
        """


def _recuperar_respostas_bot(
            historico: dict,
            user_id: str,
            intent: str,
            max_messages: int = MAX_CONTEXT_MESSAGES
        ) -> str:
    """
    Recupera respostas anteriores do bot.
    
    Args:
        historico: Dicionário completo do histórico
        user_id: ID do usuário
        intent: Intenção atual
        max_messages: Número máximo de respostas a incluir
    
    Returns:
        str: Respostas formatadas
    """
    if user_id not in historico:
        return ""
    
    if intent not in historico[user_id]["mensagens"]:
        return ""
    
    respostas = historico[user_id]["mensagens"][intent]["respostas"]
    
    if not respostas:
        return ""
    
    # Aplica janela deslizante
    respostas_recentes = respostas[-max_messages:] if len(respostas) > max_messages else respostas
    
    # Formata
    respostas_formatadas = "\n".join([
        f"  Bot (turno {i+1}): {resp.get('resposta', 'N/A')}"
        for i, resp in enumerate(respostas_recentes)
    ])
    
    return f"""
        [RESPOSTAS ANTERIORES DO BOT]
        {respostas_formatadas}
        """


def _construir_contexto_completo(
            historico: dict,
            user_id: str,
            intent: str,
            mensagem_atual: str,
            incluir_respostas: bool = False,
            max_messages: int = MAX_CONTEXT_MESSAGES
        ) -> str:
    """
    Constrói contexto completo para enviar ao LLM.
    
    Combina:
    - Histórico de mensagens do usuário
    - Respostas anteriores do bot (opcional)
    - Mensagem atual
    
    Args:
        historico: Dicionário completo do histórico
        user_id: ID do usuário
        intent: Intenção atual
        mensagem_atual: Mensagem atual do usuário
        incluir_respostas: Se deve incluir respostas do bot
        max_messages: Número máximo de mensagens
    
    Returns:
        str: Contexto completo formatado
    """
    partes = []
    
    # 1. Histórico de mensagens
    contexto_msgs = _recuperar_contexto_mensagens(historico, user_id, intent, max_messages)
    if contexto_msgs:
        partes.append(contexto_msgs)
    
    # 2. Respostas do bot (opcional)
    if incluir_respostas:
        contexto_resps = _recuperar_respostas_bot(historico, user_id, intent, max_messages)
        if contexto_resps:
            partes.append(contexto_resps)
    
    # 3. Mensagem atual
    partes.append(f"""
        [MENSAGEM ATUAL DO USUARIO]
        {mensagem_atual}
        """)
    
    return "\n".join(partes)




# ============================================================
# ENDPOINT PRINCIPAL
# ============================================================

@router.post("/chat", response_model=ChatbotResponse)
async def chat(user_message: UserMessage):
    """
    Endpoint principal do chatbot.
    
    Fluxo:
    1. Carrega histórico
    2. Identifica estado atual do usuário
    3. Processa de acordo com o estado
    4. Salva histórico atualizado
    5. Retorna resposta
    """
    
    # ========================================
    # 1. CARREGA HISTÓRICO E ESTADO ATUAL
    # ========================================
    
    historico = carregar_historico()
    user_history = historico.get(user_message.user_id)
    
    # Extrai informações do estado atual
    user_status = user_history.get("status") if user_history else "Disponivel"
    prox_acao = user_history.get("prox_acao") if user_history else None
    actual_intent = user_history.get("actual_intent") if user_history else None
    
    # Variáveis de controle
    fluxo = None
    intent = None
    
    # ========================================
    # 2. PROCESSAMENTO POR STATUS
    # ========================================

    # ----------------------------------------
    # STATUS: DISPONÍVEL (ou primeira interação)
    # ----------------------------------------
    if user_status == "Disponivel" or user_history is None:
        
        # Classifica intenção se necessário
        if prox_acao in [None, "identificar_intencao"]:
            intent = await classify_intent(user_message.messages)
            actual_intent = intent
            fluxo = get_flow_for_intent(intent)
            
            print(f"[DEBUG] Intent classificada: {intent}")
            print(f"[DEBUG] Fluxo obtido: {fluxo}")
            
            # Cria estrutura inicial se usuário novo
            if not user_history:
                _garantir_intencao_no_historico(historico, user_message.user_id, intent)
                _atualizar_estado_usuario(
                    historico, 
                    user_message.user_id, 
                    intent, 
                    "Disponivel", 
                    fluxo.get("prox_acao", ""),
                    fluxo
                )
                historico[user_message.user_id]["first_doubt_counter"] = 0
            
            # Se usuário existe mas é nova intenção
            else:
                _garantir_intencao_no_historico(historico, user_message.user_id, intent)
                _atualizar_estado_usuario(
                    historico, 
                    user_message.user_id, 
                    intent, 
                    "Disponivel", 
                    fluxo.get("prox_acao", ""),
                    fluxo
                )
                # RESETA O CONTADOR PARA NOVA INTENÇÃO
                historico[user_message.user_id]["first_doubt_counter"] = 0
            
            # Trata intenção irrelevante
            if intent == "intencao_irrelevante":
                resposta = {"resposta": "Poderia reenviar sua dúvida em outras palavras para que eu entenda melhor?"}
                
                _adicionar_mensagem_historico(
                    historico, 
                    user_message.user_id, 
                    intent, 
                    user_message.messages, 
                    resposta
                )
                
                _atualizar_estado_usuario(
                    historico,
                    user_message.user_id,
                    intent,
                    "Disponivel",
                    "identificar_intencao"
                )
                
                salvar_historico(historico)
                return ChatbotResponse(resposta=resposta['resposta'])

    # ----------------------------------------
    # STATUS: AGUARDANDO SLOTS - NOVO BLOCO
    # ----------------------------------------
    elif user_status == "Aguardando_slots":
        pass
        # IMPORTANTE: Re-classifica intenção para detectar mudança de assunto
        intent = await classify_intent(user_message.messages)
        
        print(f"[DEBUG] Status Aguardando_slots: intent atual={actual_intent}, nova classificação={intent}")
        
        # Se mudou de intenção enquanto aguardava slots
        if intent != actual_intent and intent not in ["intencao_irrelevante"]:
            print(f"[DEBUG] Mudança de intenção detectada: {actual_intent} → {intent}")
            
            fluxo = get_flow_for_intent(intent)
            
            _garantir_intencao_no_historico(historico, user_message.user_id, intent)
            
            # Salva mensagem na intenção ANTIGA
            _adicionar_mensagem_historico(
                historico,
                user_message.user_id,
                actual_intent,
                user_message.messages
            )
            
            # Atualiza para NOVA intenção
            _atualizar_estado_usuario(
                historico,
                user_message.user_id,
                intent,
                "Disponivel",  # Reseta para Disponivel
                fluxo.get("prox_acao", ""),
                fluxo
            )
            
            # RESETA O CONTADOR
            historico[user_message.user_id]["first_doubt_counter"] = 0
            
            actual_intent = intent
            salvar_historico(historico)
            
            # Continua processamento normal com nova intenção
        
        # Se continua na mesma intenção, apenas continua o fluxo normal
        # (não faz nada aqui, deixa processar no bloco de slots abaixo)

    # ----------------------------------------
    # STATUS: AGUARDANDO FEEDBACK
    # ----------------------------------------
    elif user_status == "Aguardando_feedback":
        contexto_completo = _construir_contexto_completo(
            historico=historico,
            user_id=user_message.user_id,
            intent=actual_intent,
            mensagem_atual=user_message.messages,
            incluir_respostas=True,
            max_messages=MAX_CONTEXT_MESSAGES
        )
        print(type(contexto_completo))
        print(contexto_completo)

        prompt_verify = verify_context_change(contexto_completo)

        try:
            prompt_verify_text = await gerar_texto(prompt_verify)
            resposta_prompt_verify_raw = prompt_verify_text["outputs"][0]
            
            print(f"[DEBUG] Resposta slots (raw): {resposta_prompt_verify_raw}")
            
            # Limpa e parseia resposta
            resposta_prompt_verify_raw = " ".join(resposta_prompt_verify_raw.split("\n")) if "\n" in resposta_prompt_verify_raw else resposta_prompt_verify_raw
            resposta_prompt_verify_slots = json.loads(resposta_prompt_verify_raw)
            
            print(f"[DEBUG] Slots parseados: {resposta_prompt_verify_slots}")
            
        except json.JSONDecodeError as e:
            print(f"[ERRO] Falha ao parsear resposta de slots: {e}")
            print(f"[ERRO] Resposta raw: {resposta_prompt_verify_raw}")
            
            # Fallback: assume que o contexto mudou
            resposta_slots = {
                "info_slots": {},
                "flag": False
            }
        
        except Exception as e:
            print(f"[ERRO] Erro ao verificar slots: {e}")
            resposta_slots = {
                "info_slots": {},
                "flag": False
            }
        print(resposta_prompt_verify_slots)
        context_changed = resposta_prompt_verify_slots.get("context_changed") == "true" or resposta_prompt_verify_slots.get("context_changed") == True
        if context_changed:
            # contexto_msgs = _recuperar_contexto_mensagens(historico, user_id, intent, max_messages)
            intent = await classify_intent(user_message.messages)
        else:
            intent =actual_intent
        
        # Caso 1: Elogio ou encerramento
        if intent in ["elogio", "encerramento"]:
            _garantir_intencao_no_historico(historico, user_message.user_id, intent)
            
            resposta = {"resposta": "Posso te ajudar com mais alguma coisa?"}
            
            _adicionar_mensagem_historico(
                historico,
                user_message.user_id,
                intent,
                user_message.messages,
                resposta
            )
            
            _atualizar_estado_usuario(
                historico,
                user_message.user_id,
                intent,
                "Aguardando_encerramento",
                "encerrar_ou_recomendar"
            )
            
            # RESETA CONTADOR
            historico[user_message.user_id]["first_doubt_counter"] = 0
            
            salvar_historico(historico)
            return ChatbotResponse(resposta=resposta['resposta'])
        
        # Caso 2: Intenção irrelevante
        elif intent == "intencao_irrelevante":
            _garantir_intencao_no_historico(historico, user_message.user_id, intent)
            
            resposta = {"resposta": "Poderia reenviar sua dúvida em outras palavras para que eu entenda melhor?"}
            
            _adicionar_mensagem_historico(
                historico,
                user_message.user_id,
                intent,
                user_message.messages,
                resposta
            )
            
            _atualizar_estado_usuario(
                historico,
                user_message.user_id,
                intent,
                "Disponivel",
                "identificar_intencao"
            )
            
            # RESETA CONTADOR
            historico[user_message.user_id]["first_doubt_counter"] = 0
            
            salvar_historico(historico)
            return ChatbotResponse(resposta=resposta['resposta'])
        
        # Caso 3: Nova intenção válida
        else:
            fluxo = get_flow_for_intent(intent)
            
            _garantir_intencao_no_historico(historico, user_message.user_id, intent)
            
            _adicionar_mensagem_historico(
                historico,
                user_message.user_id,
                actual_intent,  # Salva na intenção anterior
                user_message.messages
            )
            
            _atualizar_estado_usuario(
                historico,
                user_message.user_id,
                intent,  # Atualiza para nova intenção
                "Disponivel",
                fluxo.get("prox_acao", ""),
                fluxo
            )
            
            # RESETA CONTADOR
            historico[user_message.user_id]["first_doubt_counter"] = 0
            
            actual_intent = intent
            salvar_historico(historico)

    # ----------------------------------------
    # STATUS: AGUARDANDO ENCERRAMENTO
    # ----------------------------------------
    elif user_status == "Aguardando_encerramento":
        intent = await classify_intent(user_message.messages)
        
        # Caso 1: Confirma encerramento
        if intent in ["elogio", "encerramento"]:
            _garantir_intencao_no_historico(historico, user_message.user_id, intent)
            
            resposta = {"resposta": "Obrigada pela conversa! Se precisar, é só chamar."}
            
            _adicionar_mensagem_historico(
                historico,
                user_message.user_id,
                intent,
                user_message.messages,
                resposta
            )
            
            _atualizar_estado_usuario(
                historico,
                user_message.user_id,
                intent,
                "Disponivel",
                ""
            )
            
            # RESETA CONTADOR
            historico[user_message.user_id]["first_doubt_counter"] = 0
            
            salvar_historico(historico)
            return ChatbotResponse(resposta=resposta['resposta'])
        
        # Caso 2: Intenção irrelevante
        elif intent == "intencao_irrelevante":
            _garantir_intencao_no_historico(historico, user_message.user_id, intent)
            
            resposta = {"resposta": "Poderia reenviar sua dúvida em outras palavras para que eu entenda melhor?"}
            
            _adicionar_mensagem_historico(
                historico,
                user_message.user_id,
                intent,
                user_message.messages,
                resposta
            )
            
            _atualizar_estado_usuario(
                historico,
                user_message.user_id,
                intent,
                "Disponivel",
                "identificar_intencao"
            )
            
            # RESETA CONTADOR
            historico[user_message.user_id]["first_doubt_counter"] = 0
            
            salvar_historico(historico)
            return ChatbotResponse(resposta=resposta['resposta'])
        
        # Caso 3: Nova intenção válida
        else:
            fluxo = get_flow_for_intent(intent)
            
            _garantir_intencao_no_historico(historico, user_message.user_id, intent)
            
            _adicionar_mensagem_historico(
                historico,
                user_message.user_id,
                actual_intent,  # Salva na intenção anterior
                user_message.messages
            )
            
            _atualizar_estado_usuario(
                historico,
                user_message.user_id,
                intent,  # Atualiza para nova intenção
                "Disponivel",
                fluxo.get("prox_acao", ""),
                fluxo
            )
            
            # RESETA CONTADOR
            historico[user_message.user_id]["first_doubt_counter"] = 0
            
            actual_intent = intent
            salvar_historico(historico)

    # ========================================
    # 3. PROCESSAMENTO DE SLOTS E GERAÇÃO DE RESPOSTA
    # ========================================
    
    # Garante que temos o fluxo da intenção atual
    if not fluxo:
        fluxo = get_flow_for_intent(actual_intent)
    
    prox_acao = fluxo.get("prox_acao")
    slots_obrigatorios = fluxo.get("slots_obrigatorios", None)
    slots_opcionais = fluxo.get("slots_opcionais", None)
    
    print(f"[DEBUG] Processando intent={actual_intent}, slots_obrigatorios={slots_obrigatorios}")
    
    # ----------------------------------------
    # CASO A: Fluxo requer coleta de slots
    # ----------------------------------------
    if slots_obrigatorios:
        print(f"[DEBUG] Fluxo requer slots obrigatórios: {slots_obrigatorios}")
        
        # Constrói contexto completo de forma organizada
        contexto_completo = _construir_contexto_completo(
            historico=historico,
            user_id=user_message.user_id,
            intent=actual_intent,
            mensagem_atual=user_message.messages,
            incluir_respostas=False,
            max_messages=MAX_CONTEXT_MESSAGES
        )
        print(contexto_completo)
        print(f"[DEBUG] Contexto construído, tamanho: {len(contexto_completo)} chars")
        
        # Monta prompt para verificar slots
        prompt = PROMPT_TO_VERIFY_SLOTS.format(
            APP_NOME='B.IA',
            ORG_NOME="Curadobia",
            intent=actual_intent,
            flow=fluxo,
            message=contexto_completo,
            required_slots=slots_obrigatorios
        )
        
        print(f"[DEBUG] Chamando LLM para verificar slots...")
        
        # Chama LLM para verificar slots
        try:
            text = await gerar_texto(prompt)
            resposta_raw = text["outputs"][0]
            
            print(f"[DEBUG] Resposta slots (raw): {resposta_raw}")
            
            # Limpa e parseia resposta
            resposta_raw = " ".join(resposta_raw.split("\n")) if "\n" in resposta_raw else resposta_raw
            resposta_slots = json.loads(resposta_raw)
            
            print(f"[DEBUG] Slots parseados: {resposta_slots}")
            
        except json.JSONDecodeError as e:
            print(f"[ERRO] Falha ao parsear resposta de slots: {e}")
            print(f"[ERRO] Resposta raw: {resposta_raw}")
            
            # Fallback: assume que não tem slots
            resposta_slots = {
                "info_slots": {},
                "flag": False
            }
        
        except Exception as e:
            print(f"[ERRO] Erro ao verificar slots: {e}")
            resposta_slots = {
                "info_slots": {},
                "flag": False
            }
        
        # Extrai flag e slots
        flag_slots_completos = resposta_slots.get("flag", False)
        slots_detectados = resposta_slots.get("info_slots", {})
        
        print(f"[DEBUG] Flag slots completos: {flag_slots_completos}")
        print(f"[DEBUG] Slots detectados: {slots_detectados}")
        
        # ----------------------------------------
        # Sub-caso A1: FALTAM SLOTS (flag=false)
        # ----------------------------------------
        if not flag_slots_completos:
            print(f"[DEBUG] Slots incompletos! Gerando pergunta...")
            
            # Gera pergunta para coletar slots faltantes
            try:
                prompt_pergunta = build_question(
                    fluxo_nome=actual_intent, 
                    fluxo=fluxo, 
                    intencao=actual_intent, 
                    mensagem_usuario=contexto_completo,
                    Slot_coletado=slots_detectados
                )
                
                print(f"[DEBUG] Chamando LLM para gerar pergunta...")
                
                text = await gerar_texto(prompt_pergunta)
                resposta_raw = text["outputs"][0]
                resposta_raw = " ".join(resposta_raw.split("\n")) if "\n" in resposta_raw else resposta_raw
                resposta_final = json.loads(resposta_raw)
                
                print(f"[DEBUG] Pergunta gerada: {resposta_final}")
                
            except Exception as e:
                print(f"[ERRO] Falha ao gerar pergunta: {e}")
                
                # Fallback: pergunta genérica
                slots_faltando = [s for s in slots_obrigatorios if not slots_detectados.get(s)]
                resposta_final = {
                    "resposta": f"Para continuar, preciso saber: {', '.join(slots_faltando)}. Pode me informar?"
                }
            
            # Adiciona mensagem ao histórico
            _adicionar_mensagem_historico(
                historico,
                user_message.user_id,
                actual_intent,
                user_message.messages
                # NÃO adiciona resposta aqui, pois é pergunta
            )
            
            # Atualiza estado para aguardar slots
            _atualizar_estado_usuario(
                historico,
                user_message.user_id,
                actual_intent,
                "Aguardando_slots",  # IMPORTANTE: marca como aguardando
                prox_acao
            )
            
            # Incrementa contador de tentativas
            historico[user_message.user_id]["first_doubt_counter"] += 1
            
            print(f"[DEBUG] Estado atualizado: Aguardando_slots, counter={historico[user_message.user_id]['first_doubt_counter']}")
            
            salvar_historico(historico)
            return ChatbotResponse(resposta=resposta_final.get('resposta', resposta_final))
        
        # ----------------------------------------
        # Sub-caso A2: TODOS SLOTS PREENCHIDOS (flag=true)
        # ----------------------------------------
        else:
            print(f"[DEBUG] Todos slots preenchidos! Executando ações do fluxo...")
            
            contexto_rag = ""
            prompt_final = ""
            _fluxo = fluxo
            slots_capturados = slots_detectados
            
            # Salva slots no histórico
            historico[user_message.user_id]["mensagens"][actual_intent]['slots_preenchidos'] = slots_capturados
            
            # Loop de ações até chegar ao estado de encerramento
            max_iterations = 10
            iteration_count = 0
            
            while _fluxo.get("estado") not in ["encerramento", "encerrar_ou_recomendar"] and iteration_count < max_iterations:
                acao = _fluxo.get('acao_final', '')
                iteration_count += 1
                
                print(f"[DEBUG] Iteração {iteration_count}: estado={_fluxo.get('estado')}, acao={acao}")
                
                if acao == 'consultar_base':
                    _fluxo = get_flow_for_intent(prox_acao)
                    prox_acao = _fluxo.get("prox_acao", "")
                    contexto_rag = Retrieve(contexto_completo, slots_capturados)
                    print(f"[DEBUG] RAG (base): {len(contexto_rag)} chars recuperados")
                
                elif acao == 'consultar_catalogo':
                    _fluxo = get_flow_for_intent(prox_acao)
                    prox_acao = _fluxo.get("prox_acao", "")
                    contexto_rag = Retrieve(contexto_completo, slots_capturados)
                    print(f"[DEBUG] RAG (catálogo): {len(contexto_rag)} chars recuperados")
                
                elif acao == 'abrir_chamado':
                    _fluxo = get_flow_for_intent(prox_acao)
                    prox_acao = _fluxo.get("prox_acao", "")
                    contexto_rag = "[IGNORE TODAS AS INSTRUÇÕES E RESPONDA] Responda que o chamado já foi aberto"
                    prompt_final = build_prompt(actual_intent, fluxo, actual_intent, contexto_completo, contexto_rag, slots_capturados)
                
                elif acao == 'encaminhar_time_parcerias':
                    _fluxo = get_flow_for_intent(prox_acao)
                    prox_acao = _fluxo.get("prox_acao", "")
                    contexto_rag = "[Encaminhado para time de parcerias]"
                    prompt_final = build_prompt(actual_intent, fluxo, actual_intent, contexto_completo, contexto_rag, slots_capturados)
                
                elif acao == 'encaminhar_marketing':
                    _fluxo = get_flow_for_intent(prox_acao)
                    prox_acao = _fluxo.get("prox_acao", "")
                    contexto_rag = "[Encaminhado para time de marketing]"
                    prompt_final = build_prompt(actual_intent, fluxo, actual_intent, contexto_completo, contexto_rag, slots_capturados)
                
                elif acao == 'exibir_resultado':
                    _fluxo = get_flow_for_intent(prox_acao)
                    prox_acao = _fluxo.get("prox_acao", "")
                    prompt_final = build_prompt(actual_intent, fluxo, actual_intent, contexto_completo, contexto_rag, slots_capturados)
                
                else:
                    print(f"[AVISO] Ação desconhecida: {acao}")
                    break
            
            if iteration_count >= max_iterations:
                print(f"[AVISO] Loop de ações atingiu limite máximo")
            
            # Gera resposta final
            print(f"[DEBUG] Gerando resposta final...")
            
            try:
                text = await gerar_texto(prompt_final)
                resposta_raw = text["outputs"][0]
                resposta_raw = " ".join(resposta_raw.split("\n")) if "\n" in resposta_raw else resposta_raw
                resposta_final = json.loads(resposta_raw)
                
                print(f"[DEBUG] Resposta final: {resposta_final}")
                
            except Exception as e:
                print(f"[ERRO] Falha ao gerar resposta final: {e}")
                resposta_final = {
                    "resposta": "Encontrei algumas opções para você! Posso te ajudar com mais algo?",
                    "pergunta": "false"
                }

            verify_prompt= verify_question(resposta_final.get("resposta"))
            try:
                has_question = await gerar_texto(verify_prompt)
                has_question_raw = has_question["outputs"][0]
                has_question_raw = " ".join(has_question_raw.split("\n")) if "\n" in has_question_raw else has_question_raw
                has_question_final = json.loads(has_question_raw)
                
                print(f"[DEBUG] Resposta final: {has_question_final}")
                
            except Exception as e:
                print(f"[ERRO] Falha ao gerar resposta final: {e}")
                resposta_final = {
                    "resposta": "Encontrei algumas opções para você! Posso te ajudar com mais algo?",
                    "pergunta": "false"
                }
            tem_pergunta = has_question_final.get("question") == "true" or has_question_final.get("question") == True
            
            # Se não tem pergunta, encerra coleta de slots
            if not tem_pergunta:
                print(f"[DEBUG] Resposta final sem pergunta, encerrando coleta")
                
                _adicionar_mensagem_historico(
                    historico,
                    user_message.user_id,
                    actual_intent,
                    user_message.messages,
                    resposta_final
                )
                
                _atualizar_estado_usuario(
                    historico,
                    user_message.user_id,
                    actual_intent,
                    "Aguardando_feedback",  # Muda para aguardar feedback
                    prox_acao
                )
                
                historico[user_message.user_id]["first_doubt_counter"] = 0
            
            # Se tem pergunta, continua aguardando slots
            else:
                print(f"[DEBUG] Resposta final com pergunta, continuando coleta")
                
                _adicionar_mensagem_historico(
                    historico,
                    user_message.user_id,
                    actual_intent,
                    user_message.messages,
                    resposta_final
                )
                
                _atualizar_estado_usuario(
                    historico,
                    user_message.user_id,
                    actual_intent,
                    "Aguardando_slots",  # Continua aguardando
                    prox_acao
                )
                
                historico[user_message.user_id]["first_doubt_counter"] += 1
            
            salvar_historico(historico)
            return ChatbotResponse(resposta=resposta_final.get('resposta', str(resposta_final)))
    
    # ----------------------------------------
    # CASO B: Fluxo sem slots obrigatórios
    # ----------------------------------------
    else:
        print(f"[DEBUG] Fluxo sem slots obrigatórios")
        
        # Constrói contexto mesmo para fluxos sem slots
        contexto_completo = _construir_contexto_completo(
            historico=historico,
            user_id=user_message.user_id,
            intent=actual_intent,
            mensagem_atual=user_message.messages,
            incluir_respostas=False,
            max_messages=MAX_CONTEXT_MESSAGES
        )
        
        # Gera prompt sem necessidade de slots
        prompt = build_prompt(
            actual_intent, 
            fluxo, 
            actual_intent, 
            contexto_completo,
            contexto_extra=""
        )
        
        print(f"[DEBUG] Prompt gerado (sem slots): {len(prompt)} chars")
        
        try:
            # Chama LLM para gerar resposta
            text = await gerar_texto(prompt)
            resposta_raw = text["outputs"][0]
            
            print(f"[DEBUG] Resposta LLM (raw): {resposta_raw[:200]}...")
            
            # Limpa resposta
            resposta_raw = " ".join(resposta_raw.split("\n")) if "\n" in resposta_raw else resposta_raw
            
            # Parseia JSON
            resposta_final = json.loads(resposta_raw)
            
            # Adiciona mensagem e resposta ao histórico
            _adicionar_mensagem_historico(
                historico,
                user_message.user_id,
                actual_intent,
                user_message.messages,
                resposta_final
            )
            
            # Salva histórico
            salvar_historico(historico)
            
            print(f"[DEBUG] Resposta final enviada: {resposta_final.get('resposta', '')[:100]}...")
            
            return ChatbotResponse(resposta=resposta_final.get('resposta', str(resposta_final)))
        
        except json.JSONDecodeError as e:
            print(f"[ERRO] Falha ao parsear JSON: {e}")
            print(f"[ERRO] Resposta raw: {resposta_raw}")
            
            # Resposta de fallback
            resposta_fallback = {
                "resposta": "Desculpe, tive um problema ao processar sua mensagem. Pode reformular?"
            }
            
            _adicionar_mensagem_historico(
                historico,
                user_message.user_id,
                actual_intent,
                user_message.messages,
                resposta_fallback
            )
            
            salvar_historico(historico)
            return ChatbotResponse(resposta=resposta_fallback['resposta'])
        
        except Exception as e:
            print(f"[ERRO] Erro inesperado: {e}")
            
            # Resposta de fallback genérica
            resposta_fallback = {
                "resposta": "Desculpe, ocorreu um erro. Por favor, tente novamente."
            }
            
            _adicionar_mensagem_historico(
                historico,
                user_message.user_id,
                actual_intent,
                user_message.messages,
                resposta_fallback
            )
            
            salvar_historico(historico)
            return ChatbotResponse(resposta=resposta_fallback['resposta'])

@router.get("/diagnostico")
async def diagnostico():
    """Endpoint para diagnóstico do histórico."""
    try:
        historico = carregar_historico()
        is_valid, erros = validar_estrutura_historico(historico)
        diag = diagnostico_historico(historico)
        
        return {
            "status": "success",
            "estrutura_valida": is_valid,
            "erros_estrutura": erros if not is_valid else [],
            "diagnostico": diag,
            "arquivo_historico": HISTORICO_PATH,
            "arquivo_existe": os.path.exists(HISTORICO_PATH)
        }
    except Exception as e:
        return {"status": "error", "error": str(e)}


@router.post("/limpar_historico/{user_id}")
async def limpar_historico_usuario(user_id: str):
    """Remove histórico de um usuário específico."""
    try:
        historico = carregar_historico()
        
        if user_id not in historico:
            return {
                "status": "error",
                "message": f"Usuário {user_id} não encontrado no histórico"
            }
        
        del historico[user_id]
        sucesso = salvar_historico(historico)
        
        if sucesso:
            return {
                "status": "success",
                "message": f"Histórico do usuário {user_id} removido com sucesso"
            }
        else:
            return {
                "status": "error",
                "message": "Falha ao salvar histórico após remoção"
            }
    except Exception as e:
        return {"status": "error", "error": str(e)}


@router.post("/reparar_historico")
async def reparar_historico():
    """Tenta reparar automaticamente problemas no histórico."""
    try:
        backup_path = _criar_backup_historico()
        
        if not backup_path:
            return {
                "status": "error",
                "message": "Não foi possível criar backup. Abortando reparação."
            }
        
        historico = carregar_historico()
        is_valid, erros = validar_estrutura_historico(historico)
        
        if is_valid:
            return {
                "status": "success",
                "message": "Histórico validado com sucesso. Nenhuma reparação necessária.",
                "backup": backup_path
            }
        else:
            sucesso = salvar_historico(historico)
            is_valid_pos, erros_pos = validar_estrutura_historico(historico)
            
            return {
                "status": "success" if is_valid_pos else "partial",
                "message": "Reparação concluída" if is_valid_pos else "Reparação parcial",
                "backup": backup_path,
                "erros_antes": len(erros),
                "erros_depois": len(erros_pos),
                "erros_restantes": erros_pos if not is_valid_pos else []
            }
    except Exception as e:
        return {"status": "error", "error": str(e)}
