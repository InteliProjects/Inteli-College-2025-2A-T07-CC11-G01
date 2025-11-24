# -*- coding: utf-8 -*-
from typing import Dict, Any, Optional, Tuple

APP_NOME = "B.IA"
ORG_NOME = "Curadobia"


def _saida_padrao() -> str:
    """
    Mesma saída padrão do seu módulo original:
    Retorna instruções de saída estritas: uma única linha com JSON {"resposta":"..."}
    """
    return (
        "RESPONDA APENAS COM UM JSON VÁLIDO EM UMA ÚNICA LINHA. "
        "NÃO ADICIONE NENHUM TEXTO, EXPLICAÇÃO, NEM MARCAÇÕES.\n\n"
        "FORMATO OBRIGATÓRIO (EXATAMENTE ESSA ESTRUTURA DE CHAVES):\n"
        "{\n"
        '  "resposta": "<texto para o usuário>",\n'
        "}\n\n"
        "EXEMPLO (saída de uma única linha): "
        '{"resposta":"Preciso só do número do pedido."}\n'

        "REGRAS:\n"
        "- Nunca invente valores\n"
        "- O JSON deve estar estritamente dentro das chaves { } e sem texto adicional.\n"
    )


def _bloco_slots(fluxo: Optional[Dict[str, Any]]) -> str:
    """Reapresenta o bloco de slots como no seu código original (compatível)."""
    cfg = fluxo or {}
    obrig_list = cfg.get("slots_obrigatorios", []) or []
    opc_list = cfg.get("slots_opcionais", []) or []
    perguntas = cfg.get("perguntas_slots", {}) or {}

    obrig = ", ".join(obrig_list) if obrig_list else "—"
    opcs = ", ".join(opc_list) if opc_list else "—"
    perguntas_fmt = "\n".join([f"- {k}: \"{v}\"" for k, v in perguntas.items()]) or "—"
    acao_final = cfg.get("acao_final", "")
    prox_acao = cfg.get("prox_acao", "")
    fallback = cfg.get("fallback", "")

    return (
        "[COLETA DE SLOTS]\n"
        f"- Obrigatórios: {obrig}\n"
        f"- Opcionais: {opcs}\n"
        "Perguntas:\n"
        f"{perguntas_fmt}\n"
        "Quando todos os obrigatórios forem preenchidos:\n"
        f"- acao_final = \"{acao_final}\"\n"
        f"- prox_acao = \"{prox_acao}\"\n"
        f'Fallback (se usuário estiver confuso ou fora do tema): "{fallback}".\n'
        "- Verifique se algum slot obrigatório já foi fornecido na mensagem do usuário; se sim, use o valor e não pergunte novamente.\n"
    )


def _compose_system_and_user_question_v2(app_name: str, org_name: str, fluxo: Dict[str, Any],
                                        intencao: str, mensagem_usuario: str,
                                        contexto_extra: str, slots_info: str,
                                        Slot_coletado: str) -> Tuple[str, str]:
    """
    System + user text para a tarefa: gerar UMA resposta textual (JSON {"resposta":"..."})
    contendo as perguntas necessárias para coletar TODAS as informações que faltam,
    baseada estritamente na mensagem do usuário e no fluxo.

    Observação importante: este prompt será executado apenas quando já foi identificado
    previamente que NÃO há informações suficientes. Portanto, **não é necessário** verificar
    se falta informação — apenas gere as perguntas que coletam:
      - todos os slots obrigatórios faltantes, e
      - quaisquer slots opcionais que sejam necessários para contextualizar/solucionar o caso.
    """
    fluxo_repr = fluxo or {}

    system_text = f"""
[CONTEXTO]
Você é {app_name}, assistente virtual da {org_name}. Sua missão aqui é GERAR PERGUNTAS para recolher TODAS as informações que (já foi identificado que) faltam para avançar no fluxo.

[ROLE]
{app_name} — objetivo: produzir, de forma direta e completa, perguntas que permitam ao usuário fornecer todas as informações pendentes.

[INSTRUÇÕES (ESSA TAREFA) - ATENÇÃO]
1. Este prompt será executado somente quando já se sabe que há informações faltando. Portanto, **NÃO** faça checagens para decidir se falta algo — simplesmente **gere as perguntas necessárias**.
2. Baseie-se **exclusivamente** na mensagem do usuário e no bloco [FLUXO ATUAL] (e em Slot_coletado, se houver) para compor as perguntas.
3. Gere perguntas que cubram:
   - **TODOS** os slots listados em `fluxo['slots_obrigatorios']` que ainda não foram preenchidos (esses são obrigatórios), e
   - **quaisquer slots opcionais** listados em `fluxo['slots_opcionais']` **que sejam necessários** para entender ou resolver o caso (ex.: foto do problema, data, endereço).
   Você irá conferir os slots faltantes com base na mensagem do usuário e em slot_coletado: {Slot_coletado}
4. A saída deve ser UMA ÚNICA LINHA JSON seguindo exatamente o formato do bloco [SAIDA] (veja abaixo). O campo "resposta" deve conter o texto das perguntas a serem apresentadas ao usuário.
5. Formatação da resposta (campo "resposta"):
   - Pode agrupar as perguntas em uma única string, separadas por quebras de linha `\n` ou por numeração simples (1., 2., ...).
   - Cada pergunta deve ser independente e curta (preferencialmente <= 160 caracteres).
   - Combine frases de `fluxo['perguntas_slots']` quando fizer sentido para economizar espaço e clareza.
   - Se for possível coletar todas as informações em UMA única pergunta natural, faça isso; caso contrário, liste as perguntas separadas.
6. Seja objetivo: não ofereça explicações, opções extras ou instruções adicionais — apenas as perguntas necessárias.
7. Nunca invente valores nem confirme inferências ambíguas. Se algo foi inferido e já está em Slot_coletado, você pode referir-se a ele brevemente.
8. Se, por algum motivo, não houver nenhuma informação faltando (fluxo vazio ou lista vazia), responda com:
   {{"resposta":"Todas as informações obrigatórias já foram fornecidas."}}
9. Responda sempre em português.
""".strip()

    system_text += f"\n\n[FLUXO ATUAL]\n{intencao}: {fluxo_repr}\n\n[CONSTRAINTS]\n- Avalie apenas o que está no bloco [FLUXO ATUAL], na mensagem do usuário e em Slot_coletado.\n- Não buscar informações externas.\n\n[SAIDA]\n{_saida_padrao()}"

    user_text = f"""
[USUARIO]
{mensagem_usuario}

{slots_info}
Slot preenchido com:{Slot_coletado}

[BASE DE CONHECIMENTO]
{contexto_extra}
""".strip()

    return system_text, user_text


def build_question(fluxo_nome: str, fluxo: Optional[Dict[str, Any]], intencao: str,
                   mensagem_usuario: str, contexto_extra: str = "", Slot_coletado: str = "") -> str:
    """
    Gera o prompt completo (envelope Mistral Instruct) pronto para enviar ao LLM,
    com instruções explícitas para criar as perguntas que coletem todas as informações
    faltantes (obrigatórias e opcionais necessárias), baseada na mensagem do usuário e no fluxo.

    Mantém o mesmo formato de saída (_saida_padrao) — o LLM deve retornar uma única linha
    contendo {"resposta":"<texto com as perguntas>"}.
    """
    fluxo = fluxo or {}
    slots_info = _bloco_slots(fluxo)
    system_text, user_text = _compose_system_and_user_question_v2(
        APP_NOME, ORG_NOME, fluxo, intencao, mensagem_usuario, contexto_extra, slots_info, Slot_coletado
    )

    mistral_wrapped = "<s>[INST] <<SYS>>\n" + system_text + "\n<</SYS>>\n\n" + user_text + "\n[/INST]"

    return mistral_wrapped