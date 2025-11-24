# app/core/flow_manager.py
from typing import Dict, Any, Optional
import re

# ----------------------------
# Fluxo embutido (equivalente ao YAML)
# ----------------------------
FLOWS: Dict[str, Dict[str, Any]] = {
    "saudacao": {
        "estado": "saudacao",
        "aliases": ["cumprimento"],
        "resposta_padrao": "olá sou a B.IA, assistente da Curadobia. como posso te ajudar?",
        "prox_acao": "identificar_intencao",
    },
    "identificar_intencao": {
        "estado": "identificar_intencao",
        "acao_final": "classificar_intencao",
        "mapeamento": {
            "pedido_sugestao": "pedido_sugestao",
            "duvida_compra": "duvida_compra",
            "intencao_compra": "intencao_compra",
            "reclamacao": "reclamacao",
            "pedido_parceria": "pedido_parceria",
            "pedido_midia": "pedido_midia",
            "feedback_positivo": "feedback_positivo",
            "encerramento": "encerrar",
            "intencao_irrelevante": "pedir_esclarecimento",
        },
    },
    "pedido_sugestao": {
        "estado": "pedido_sugestao",
        "descricao": "Usuária pede sugestões de produtos para uma ocasião específica",
        "slots_obrigatorios": ["ocasiao"],
        "slots_opcionais": ["produto", "estilo_preferido", "faixa_preco"],
        "perguntas_slots": {
            "produto": "Qual produto te interessa?",
            "ocasiao": "É para alguma ocasião específica (ex.: trabalho, festa, entrevista)?",
            "estilo_preferido": "Você prefere algum estilo (ex.: casual, elegante, esportivo)?",
            "faixa_preco": "Tem alguma faixa de preço em mente?",
        },
        "acao_final": "consultar_catalogo",
        "fallback": "fallback_inteligente",
        "prox_acao": "fornece_info",
    },
    "intencao_compra": {
        "estado": "intencao_compra",
        "descricao": "Usuária demonstra intenção direta de comprar um item específico",
        "slots_obrigatorios": ["produto"],
        "perguntas_slots": {
            "produto": "De qual produto você precisa? Posso verificar disponibilidade e opções."
        },
        "acao_final": "consultar_catalogo",
        "fallback": "fallback_inteligente",
        "prox_acao": "fornece_info",
    },
    "duvida_compra": {
        "estado": "duvida_compra",
        "descricao": "Usuária tem dúvidas sobre compra, frete, troca, devolução, pagamento, etc.",
        "slots_obrigatorios": ["topico"],
        "perguntas_slots": {
            "topico": "Sobre qual assunto é sua dúvida? (frete, troca/devolução, entrega, pagamento, tamanho)"
        },
        "acao_final": "consultar_base",
        "prox_acao": "fornece_info",
    },
    "reclamacao": {
        "estado": "reclamacao",
        "descricao": "Usuária quer registrar uma reclamação ou problema com um pedido ou produto",
        "slots_obrigatorios": ["descricao"],
        "perguntas_slots": {
            "tipo": "Qual é o tipo da reclamação? (tamanho, defeito, atraso, outro)",
        },
        "acao_final": "abrir_chamado",
        "prox_acao": "fornece_info",
    },
    "pedido_parceria": {
        "estado": "pedido_parceria",
        "descricao": "Usuária quer propor uma parceria comercial ou institucional",
        "slots_obrigatorios": ["nome", "empresa", "email"],
        "perguntas_slots": {
            "nome": "Qual é o seu nome?",
            "empresa": "Qual empresa você representa?",
            "email": "Qual é o seu e-mail para contato?",
        },
        "acao_final": "encaminhar_time_parcerias",
        "prox_acao": "encerrar",
    },
    "pedido_midia": {
        "estado": "pedido_midia",
        "descricao": "Usuária quer propor uma ação de mídia, publicidade ou divulgação",
        "slots_obrigatorios": ["tipo", "contato"],
        "perguntas_slots": {
            "tipo": "Qual o tipo do seu conteúdo?",
            "contato": "Pode informar um e-mail/telefone para contato?",
        },
        "acao_final": "encaminhar_marketing",
        "prox_acao": "encerrar",
    },
    "feedback_positivo": {
        "estado": "feedback_positivo",
        "descricao": "Usuária elogia ou agradece pela ajuda, atendimento ou produtos",
        "resposta_padrao": "Que bom saber! Obrigada pelo feedback 💜",
        "prox_acao": "encerrar_ou_recomendar",
    },
    "pedir_esclarecimento": {
        "estado": "pedir_esclarecimento",
        "descricao": "Usuária expressa algo irrelevante, confuso ou não relacionado ao contexto",
        "resposta_padrao": "Não entendi muito bem. Pode explicar melhor o que você precisa?",
        "prox_acao": "identificar_intencao",
    },
    "fornece_info": {
        "estado": "fornece_info",
        "descricao": "Usuária fornece as informações solicitadas (slots) para avançar no fluxo",
        "slots_obrigatorios": [],
        "acao_final": "exibir_resultado",
        "prox_acao": "encerrar_ou_recomendar",
    },
    "fallback_inteligente": {
        "estado": "fallback_inteligente",
        "descricao": "Usuária não fornece as informações solicitadas (slots) ou respostas irrelevantes",
        "condicao_entrada": "resultado_vazio_ou_pouco_relevante",
        "resposta_padrao": "Não encontrei exatamente isso, mas encontrei opções relacionadas: {{produtos_relacionados}}",
        "prox_acao": "encerrar_ou_recomendar",
    },
    "encerrar_ou_recomendar": {
        "estado": "encerrar_ou_recomendar",
        "descricao": "Usuária pode encerrar a conversa ou pedir mais ajuda/sugestões",
        "pergunta": "Posso te ajudar com mais alguma coisa?",
        "opcoes": {"sim": "pedido_sugestao", "nao": "encerrar"},
    },
    "encerrar": {
        "estado": "encerramento",
        "descricao": "Usuária encerra a conversa ou não quer mais ajuda",
        "resposta_padrao": "Obrigada pela conversa! Se precisar, é só chamar.",
    },
}

# ----------------------------
# Regras adicionais de resolução
# ----------------------------

# Sinônimos vindos do modelo que não existem como estado no fluxo
# (ex.: modelo retorna "elogio", mas o estado do fluxo é "feedback_positivo")
SYNONYMS_MAP: Dict[str, str] = {
    "elogio": "feedback_positivo",
    "duvida_troca": "duvida_compra",
}

def _normalize(text: Optional[str]) -> str:
    return (text or "").strip().lower()

def _build_alias_index(flows: Dict[str, Dict[str, Any]]) -> Dict[str, str]:
    """
    Cria índice alias -> estado
    Ex.: "cumprimento" -> "saudacao"
    """
    idx: Dict[str, str] = {}
    for state_name, data in flows.items():
        aliases = data.get("aliases", []) or []
        for a in aliases:
            idx[_normalize(a)] = state_name
    return idx

def _resolve_via_mapping(intent_norm: str, flows: Dict[str, Dict[str, Any]]) -> Optional[str]:
    """
    Usa o mapeamento em identificar_intencao.mapeamento (se existir).
    Ex.: 'encerramento' -> 'encerrar'
    """
    ident = flows.get("identificar_intencao", {})
    mapping = ident.get("mapeamento", {}) or {}
    target = mapping.get(intent_norm)
    if target and target in flows:
        return target
    return None

def resolve_state_name(intent_label: str) -> str:
    """
    Resolve o NOME DO ESTADO a partir do rótulo de intenção do modelo.
    Estratégia:
      1) match direto pelo nome do estado
      2) aliases (ex.: 'cumprimento' -> 'saudacao')
      3) mapping (identificar_intencao.mapeamento)
      4) sinônimos (ex.: 'elogio' -> 'feedback_positivo')
      5) fallback 'pedir_esclarecimento'
    """
    flows = FLOWS
    intent_norm = _normalize(intent_label)

    # 1) Match direto por estado
    if intent_norm in flows:
        return intent_norm

    # 2) Aliases
    alias_idx = _build_alias_index(flows)
    if intent_norm in alias_idx:
        return alias_idx[intent_norm]

    # 3) Mapeamento (do estado 'identificar_intencao')
    target = _resolve_via_mapping(intent_norm, flows)
    if target:
        return target

    # 4) Sinônimos -> repete resolução a partir do sinônimo
    if intent_norm in SYNONYMS_MAP:
        syn = SYNONYMS_MAP[intent_norm]
        return resolve_state_name(syn)

    # 5) Fallback
    return "pedir_esclarecimento"

def get_flow_for_intent(intent_label: str) -> Dict[str, Any]:
    """
    Retorna o bloco do fluxo (dict) correspondente ao rótulo de intenção.
    """
    state_name = resolve_state_name(intent_label)
    return FLOWS[state_name]

# ----------------------------
# Helpers opcionais (úteis no endpoint)
# ----------------------------

def project_response_for_state(state_name: str) -> Dict[str, Any]:
    """
    Projeta apenas os campos esperados pela sua resposta (estado, resposta_padrao, prox_acao, slots, perguntas).
    Útil caso seu schema de saída seja mais restrito.
    """
    block = FLOWS[state_name]
    allowed_keys = {
        "estado",
        "resposta_padrao",
        "prox_acao",
        "slots_obrigatorios",
        "slots_opcionais",
        "perguntas_slots",
        "acao_final",
        "fallback",
        "pergunta",
        "opcoes",
        "descricao",
        "condicao_entrada",
    }
    return {k: v for k, v in block.items() if k in allowed_keys}

# Execução direta para teste rápido:
if __name__ == "__main__":
    tests = [
        "cumprimento",       # via alias -> saudacao
        "encerramento",      # via mapping -> encerrar
        "elogio",            # synonym -> feedback_positivo
        "duvida_troca",      # synonym -> duvida_compra
        "intencao_compra",   # match direto
        "pedido_sugestao",   # match direto
        "coisa_aleatoria",   # fallback
    ]
    for t in tests:
        state = resolve_state_name(t)
        print(f"{t!r} -> {state!r} -> {project_response_for_state(state)}")
