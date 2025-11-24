# Mapeamento de Intenções

## Introdução

O **mapeamento de intenções** é um passo fundamental no desenvolvimento do chatbot da Curadobia, pois permite que o sistema compreenda corretamente o que cada cliente deseja ao interagir com a plataforma. Cada **intenção** representa o objetivo por trás da mensagem enviada pelo usuário — seja uma dúvida, solicitação ou pedido específico. Ao identificar essas intenções de forma clara e estruturada, conseguimos treinar o modelo de **Processamento de Linguagem Natural (PLN)** para responder de maneira mais **personalizada, precisa e alinhada ao tom humano e consultivo da marca**.

Além de melhorar a qualidade das respostas, o mapeamento possibilita:

- **Escalabilidade no atendimento**, com automação das interações mais frequentes.
- **Manutenção da identidade da marca**, garantindo linguagem próxima e acessível.
- **Otimização do tempo da equipe**, que poderá focar em casos mais complexos.
- **Base de aprendizado contínuo**, para evolução constante do chatbot.

## O que são Triggers

Cada intenção mapeada está associada a um **trigger**, que é a ação específica que o chatbot executará ao reconhecer aquela intenção. Os triggers definem **o comportamento do bot diante de determinada mensagem**, podendo incluir:

- Enviar uma resposta pronta ou personalizada.
- Consultar a base de dados de produtos.
- Acionar um fluxo de recomendação.
- Redirecionar para atendimento humano.
- Executar integrações com sistemas externos.

Dessa forma, o trigger é o elo entre o **entendimento da intenção** e a **execução de uma ação que resolva a necessidade do cliente**.

---

## Tabela de Intenções

| Intenção | Descrição | Subcategorias | Exemplos | Trigger | Descrição do Trigger |
|----------|-----------|---------------|----------|---------|----------------------|
| **cumprimento** | Mensagens de saudação, agradecimento ou elogio ao atendimento. Normalmente, será a mensagem que irá inicar a interação | saudacao | Bom dia, Bia, Me chamo [nome]. Tudo bom?! | responder_cumprimento | Responde o cumprimento com um tom acolhedor, se introduzindo como o bot da Bia  |
| **encerramento** | Indica que a conversa chegou ao fim ou que o cliente está satisfeito | conclusao, encerramento_dialogo, resposta_afirmativa | Oi Deu tudo certo sim Obrigada pela assistência | finalizar_conversa | Encerra a conversa e se coloca à disposição |
| **duvida_compra** | Perguntas sobre etapas da jornada de compra | duvida_site, duvida_envio, duvida_frete, duvida_prazo | Olá, bom dia! Eu ainda não recebi os bodys, que estranho né? O prazo de entrega é esse mesmo? | consultar_base | Consulta a base de dados e responde de forma assertiva |
| **pedido_sugestao** | Solicitação de ideias ou recomendações de roupas | — | bia gosto muito das suas bolsas . poderia passar umas dicas ?? não encontrei no seu site … | enviar_sugestao | Oferece sugestão personalizada de roupa |
| **pedido_parceria** | Contato para propor parcerias ou oferecer produtos/serviços | pedido_parceria_empresa, pedido_parceria_pessoal | olá  bia!  te vi no post da (influenciadora)  amei o seu perfil  eu tenho uma marca de joias autorais, com design minimalista e ouro sustentável  adoraria te apresentar   também gostaria de conversar sobre divulgacao, se houver interesse, claro :)  muito obrigada   um abraço | solicitar_humano | Encaminha para contato humano |
| **reclamacao** | Queixas sobre produtos, entrega ou atendimento | frustracao_leve, reclamacao_entrega, reclamacao_produto, reclamacao_atendimento | olá como falo com alguém daí comprei um body e paguei frete de 7 dias úteis pra levar pra uma viagem agora na sexta mas a peça ainda não chegou era pra ter chegado ontem com quem falo b ??? | responder_reclamacao | Se desculpa e inicia tratativa de resolução |
| **intencao_irrelevante** | Mensagens sem relação com o atendimento | sem_intencao_clara | e eu, como estou na praia, torcendo para não baixar!!!!!🤣🤣🤣 | entender_intencao | Solicita mais detalhes para compreender melhor |
| **intencao_compra** | Demonstração de interesse em adquirir um produto | pedido_compra | tenho interesse nessa jaqueta | enviar_link_compra | Fornece link para compra do produto desejado |
| **pedido_midia** | Solicitação de fotos, vídeos ou outros materiais | pedido_midia | bom dia! consegue me mandar o vídeo? | enviar_midia | Envia a mídia solicitada |
| **elogio** | O cliente demonstra satisfação sobre algum serviço ou produto | agradecimento, elogio_atendimento, elogio_site | obrigada pelo convite! adorei a minha sandalia nova! ♥️ | responder_elogio | Responde o elogio com mensagem positiva e acolhedora |
| **duvida_troca** | Perguntas sobre trocas, devoluções ou processos relacionados | pedido_troca, duvida_devolucao, pedido_devolucao | oi boa tarde adquiri uma máxi pantalona valéria mansur p ficou enorme como proceder p troca? | solicitar_humano | Encaminha para atendimento humano ou base de dados |

---
