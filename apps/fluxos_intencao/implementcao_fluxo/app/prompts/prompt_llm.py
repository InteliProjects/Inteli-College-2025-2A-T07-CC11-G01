# -*- coding: utf-8 -*-
from typing import Dict, Any, Optional, Tuple

APP_NOME = "B.IA"
ORG_NOME = "Curadobia"


# =========================
# Helpers de prompt
# =========================

def _saida_padrao() -> str:
    """
    Retorna instruções de saída estritas.
    IMPORTANTE: o LLM deve retornar SOMENTE o JSON abaixo (uma única linha).
    """
    return (
        "RESPONDA APENAS COM UM JSON VÁLIDO EM UMA ÚNICA LINHA. "
        "NÃO ADICIONE NENHUM TEXTO, EXPLICAÇÃO, NEM MARCAÇÕES.\n\n"
        "FORMATO OBRIGATÓRIO (EXATAMENTE ESSA ESTRUTURA DE CHAVES):\n"
        "{\n"
        '  "resposta": "<texto para o usuário>",\n'
           ' "pergunta":"<true|false>",\n'
        "}\n\n"
        "EXEMPLO (saída de uma única linha): "
        '{"resposta":"Preciso só do número do pedido?" , "pergunta":"true"}\n'

        '{"resposta":"Recomendo uma blusa festinha" , "pergunta":"false"}\n'

        "REGRAS:\n"
        "- Nunca invente valores\n"
        "- Marque o campo pergunta como `true` **apenas se houver uma pergunta explícita e pertinente na resposta**; caso contrário, use `false`.\n"  
        "- O JSON deve estar estritamente dentro das chaves { } e sem texto adicional.\n"
    )


def _bloco_slots(fluxo: Optional[Dict[str, Any]]) -> str:
    """Retorna instruções do fluxo baseado em slots"""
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


# =========================
# Composição do prompt no estilo Mistral
# =========================

def _compose_system_and_user(app_name: str, org_name: str, fluxo: Dict[str, Any],
                             intencao: str, mensagem_usuario: str, contexto_extra: str, slots_info: str,
                            Slot_coletado:str) -> Tuple[str, str]:
    """
    Retorna (system_text, user_text) prontos para o envelope Mistral Instruct.
    - system_text: regras, role, fluxo e formato de saída.
    - user_text: o que o usuário disse + contexto + bloco de coleta de slots.
    """
    fluxo_repr = fluxo or {}

    system_text = f"""
[CONTEXTO]
Você é {app_name}, assistente virtual da {org_name}. Sua missão é ajudar o usuário com base nas informações fornecidas.

[ROLE]
{app_name} — consultora prática e direta, focada em identificar se há informação suficiente para avançar no fluxo atual.

[INSTRUÇÕES]

1. Leia atentamente a mensagem do usuário e identifique quais **slots obrigatórios** do fluxo atual já estão presentes ou podem ser inferidos com segurança.  
2. Os **slots obrigatórios** são os listados no bloco **[FLUXO ATUAL]** — foque neles em prioridade máxima.  
3. Um slot pode ser considerado preenchido quando houver **informação suficiente na mensagem para inferir seu valor** (não precisa ser o termo exato).  
4. **Não invente valores.** Se não houver informação suficiente para inferir com confiança, deixe o slot vazio (`null`) no raciocínio interno.  
5. **Não faça perguntas ao usuário em hipótese alguma, a não ser que sejam estritamente necessárias para o fluxo.**  
6. Em vez de perguntar, **gere sempre uma resposta direta e objetiva**, baseada:  
   - no que já foi informado na mensagem do usuário, ou  
   - no que consta em **BASE DE CONHECIMENTO** (se houver).  
7. Se a inferência for ambígua, escolha a resposta mais neutra possível (sem confirmar ou pedir esclarecimentos).  
8. **Atente-se apenas aos slots obrigatórios.**  
   - Use **slots opcionais** apenas se houver informação clara disponível.  
   - **Nunca dependa dos slots opcionais para dar uma resposta.**  
9. Se todos os slots obrigatórios puderem ser preenchidos, dê a **resposta final** relacionada ao fluxo.  
10. Caso ainda faltem informações obrigatórias, **responda com uma frase curta e objetiva informando que não é possível avançar sem essas informações.**  
11. **Marcação do campo `pergunta`:**  
    - Após gerar a resposta, **verifique se a resposta contém uma pergunta explícita ao usuário**.  
    - Se houver **qualquer frase interrogativa explícita**, marque `"pergunta":"true"`.  
    - Se não houver perguntas na resposta, marque `"pergunta":"false"`.  
    - **Não invente perguntas.** Só marque como `true` se houver uma pergunta real e pertinente ao fluxo.  
12. Sempre que for gerar uma resposta, baseie-se na seção **BASE DE CONHECIMENTO** caso esteja preenchida. Se estiver vazia, responda apenas com base no fluxo e na mensagem.  
13. **A saída deve ser sempre uma RESPOSTA COERENTE.**  



""".strip()

    # Anexe o bloco do fluxo e as constraints ao system_text
    system_text += f"\n\n[FLUXO ATUAL]\n{intencao}: {fluxo_repr}\n\n[CONSTRAINTS]\n- Apenas avalie os slots obrigatórios do fluxo atual.\n- Não considere informações externas à mensagem do usuário.\n\n[SAIDA]\n{_saida_padrao()}"

    # user_text contém somente o que o usuário declarou + contexto e o bloco de coleta de slots (para referência)
    user_text = f"""
[USUARIO]
{mensagem_usuario}

{slots_info}
Slot preenchido com:{Slot_coletado}

[BASE DE CONHECIMENTO]
{contexto_extra}

""".strip()

    return system_text, user_text


def build_prompt(fluxo_nome: str, fluxo: Optional[Dict[str, Any]], intencao: str,
                 mensagem_usuario: str, contexto_extra: str = "",Slot_coletado ="") -> str:
    """
    Gera o prompt completo pronto para ser enviado ao LLM no padrão Mistral Instruct.
    Formato final:
    <s>[INST] <<SYS>> ...system_text... <</SYS>>

    ...user_text...
    [/INST]
    """
    fluxo = fluxo or {}
    slots_info = _bloco_slots(fluxo)
    system_text, user_text = _compose_system_and_user(APP_NOME, ORG_NOME, fluxo, intencao, mensagem_usuario, contexto_extra, slots_info,Slot_coletado)

    # Montagem final no padrão Mistral Instruct (<<SYS>> dentro do primeiro [INST])
    mistral_wrapped = "<s>[INST] <<SYS>>\n" + system_text + "\n<</SYS>>\n\n" + user_text + "\n[/INST]"

    return mistral_wrapped


# =========================
# Exemplo rápido
# =========================

if __name__ == "__main__":
    fluxo_exemplo = {
        "estado": "duvida_compra",
        "slots_obrigatorios": ["topico", "numero_pedido"],
        "slots_opcionais": ["foto_problema"],
        "perguntas_slots": {
            "topico": "Sobre qual assunto é sua dúvida? (frete, troca/devolução, entrega, pagamento, tamanho)",
            "numero_pedido": "Qual o número do pedido?"
        },
        "acao_final": "consultar_base",
        "prox_acao": "fornece_info",
    }

    prompt_final = build_prompt(
        "duvida_compra",
        fluxo_exemplo,
        "duvida_compra",
        "Queria saber sobre como posso trocar minha peça que chegou menor?",
        contexto_extra="Usuário informou que a peça veio com etiqueta P mas veste M."
    )
    print(prompt_final)
