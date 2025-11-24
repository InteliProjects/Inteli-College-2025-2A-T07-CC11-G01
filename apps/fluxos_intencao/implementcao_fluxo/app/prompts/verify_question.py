# -*- coding: utf-8 -*-
from typing import Tuple

APP_NOME = "B.IA"
ORG_NOME = "Curadobia"

def _saida_padrao() -> str:
    """
    Saída padrão: JSON de uma linha com {"question": true/false}.
    """
    return (
        "RESPONDA APENAS COM UM JSON VÁLIDO EM UMA ÚNICA LINHA. "
        "NÃO ADICIONE NENHUM TEXTO, EXPLICAÇÃO OU MARCAÇÕES.\n\n"
        "FORMATO OBRIGATÓRIO:\n"
        '{"question": true}\n'
        "OU\n"
        '{"question": false}\n'
        "- Sempre use apenas true ou false.\n"
        "- Nunca invente valores.\n"
    )

def _compose_prompt(texto_usuario: str) -> Tuple[str, str]:
    """
    Cria o prompt para o LLM:
    verificar se o texto dado é uma pergunta ou não.
    """
    system_text = f"""
[CONTEXTO]
Você é {APP_NOME}, assistente virtual da {ORG_NOME}. 
Sua missão: analisar o texto do usuário e determinar se ele é uma pergunta ou não.

[INSTRUÇÕES]
1. Receba apenas o texto do usuário.
2. Responda com uma única linha JSON: {{ "question": true }} se for pergunta, {{ "question": false }} caso contrário.
3. Não adicione explicações, exemplos ou qualquer outro texto.
4. Sempre responda em português.
[SAIDA]
{_saida_padrao()}
""".strip()

    user_text = f"""
[USUARIO]
{texto_usuario}
""".strip()

    return system_text, user_text

def verify_question(texto_usuario: str) -> str:
    """
    Retorna o envelope pronto para enviar ao LLM para classificar o texto como pergunta ou não.
    """
    system_text, user_text = _compose_prompt(texto_usuario)
    mistral_wrapped = "<s>[INST] <<SYS>>\n" + system_text + "\n<</SYS>>\n\n" + user_text + "\n[/INST]"
    return mistral_wrapped
