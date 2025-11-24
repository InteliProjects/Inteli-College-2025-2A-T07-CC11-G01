# -*- coding: utf-8 -*-
from typing import Tuple

APP_NOME = "B.IA"
ORG_NOME = "Curadobia"


def _saida_padrao() -> str:
    """
    Saída padrão: JSON de uma linha com {"context_changed": true/false}.
    """
    return (
        "RESPONDA APENAS COM UM JSON VÁLIDO EM UMA ÚNICA LINHA. "
        "NÃO ADICIONE NENHUM TEXTO, EXPLICAÇÃO OU MARCAÇÕES.\n\n"
        "FORMATO OBRIGATÓRIO:\n"
        '{"context_changed": true}\n'
        "OU\n"
        '{"context_changed": false}\n'
        "- Sempre use apenas true ou false.\n"
        "- Nunca invente valores.\n"
    )


def _compose_prompt(mensagem_atual: str, historico_texto: str = "—") -> Tuple[str, str]:
    """
    Cria o prompt para o LLM usando apenas a string da mensagem atual.
    O histórico é opcional e por padrão será vazio.
    """
    system_text = f"""
[CONTEXTO]
Você é {APP_NOME}, assistente virtual da {ORG_NOME}.
Sua missão: determinar se o contexto da conversa mudou com base na mensagem atual do usuário e no histórico de mensagens e respostas.

[INSTRUÇÕES]
1. Receba a mensagem atual do usuário e o histórico de mensagens/respostas.
2. Analise se a mensagem atual altera ou muda o contexto da conversa.
3. Responda com uma única linha JSON:
   - {{ "context_changed": true }} se houver mudança de contexto.
   - {{ "context_changed": false }} se o contexto permanecer o mesmo.
4. Não adicione explicações, exemplos ou qualquer outro texto.
5. Sempre responda em português.

[SAÍDA]
{_saida_padrao()}
""".strip()

    user_text = f"""
[HISTÓRICO]
{historico_texto}

[MENSAGEM ATUAL]
{mensagem_atual}
""".strip()

    return system_text, user_text


def verify_context_change(mensagem_atual: str, historico_texto: str = "—") -> str:
    """
    Retorna o prompt pronto no formato esperado pelo modelo (Mistral).
    
    Args:
        mensagem_atual: Mensagem atual do usuário (string)
        historico_texto: Histórico em formato de string (opcional)
    
    Returns:
        str: Prompt pronto para envio ao LLM
    """
    system_text, user_text = _compose_prompt(mensagem_atual, historico_texto)
    mistral_wrapped = (
        "<s>[INST] <<SYS>>\n"
        + system_text
        + "\n<</SYS>>\n\n"
        + user_text
        + "\n[/INST]"
    )
    return mistral_wrapped
