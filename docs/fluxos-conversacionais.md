# Fluxos Conversacionais

&emsp;&emsp; Os fluxos conversacionais representam a estrutura lógica de um diálogo entre um usuário e um sistema de atendimento automatizado, como chatbots ou assistentes virtuais. Eles descrevem os caminhos possíveis de interação, desde a entrada inicial do usuário (saudação, dúvida, solicitação) até o desfecho da conversa (encerramento ou encaminhamento para um atendente humano). Esse tipo de modelagem é essencial para garantir que o *bot* compreenda diferentes intenções, forneça respostas adequadas e mantenha a coerência no diálogo, conduzindo a conversa de forma natural. Para isso, os fluxos são organizados em estados (como saudação, pedido de sugestão, reclamação) e transições, que determinam como a conversa evolui a partir da intenção detectada.

&emsp;&emsp;Ao estruturar fluxos conversacionais, busca-se criar uma experiência de atendimento eficiente, clara e personalizada, permitindo que o usuário alcance seus objetivos — seja obter informações, registrar uma reclamação, pedir uma sugestão de produto ou simplesmente encerrar a conversa — de maneira fluida e intuitiva. Nesse sentido, este documento descreve os estados conversacionais e suas transições dentro do fluxo de atendimento automatizado da empresa parceira, considerando intenções, *triggers* e possíveis caminhos que um usuário pode seguir durante a interação.

&emsp;&emsp; Para a construção dos fluxos conversacionais, o grupo iniciou o trabalho analisando os dados fornecidos pela empresa parceira, que incluíam registros de interações anteriores com clientes, principais dúvidas recorrentes, pedidos e reclamações. Esse levantamento permitiu identificar padrões de linguagem, expressões mais utilizadas e os temas mais frequentes abordados pelos usuários, conforme apresentado no *notebook* [01-exploracao-dataset.ipynb](../notebooks/Sprint%201/01-exploracao-dataset.ipynb). A partir dessa leitura crítica, as informações foram categorizadas em intenções, ou seja, objetivos explícitos ou implícitos que motivam a fala do cliente, como por exemplo: realizar uma compra, tirar alguma dúvida do processo, registrar uma reclamação ou pedir uma sugestão de produto.

&emsp;&emsp; Os estados do fluxo conversacional representam as diferentes etapas ou situações em que a interação entre usuário e chatbot pode se encontrar. Cada estado é responsável por organizar a lógica da conversa, determinando qual será a resposta do sistema e quais informações adicionais precisam ser coletadas para dar continuidade ao diálogo. Por exemplo, estados como **saudacao**, **pedido_sugestao** ou **reclamacao** definem não apenas a mensagem a ser retornada, mas também os possíveis caminhos de transição para outros estados. Dessa forma, os estados funcionam como blocos estruturais que orientam a jornada do usuário, garantindo clareza, coerência e objetividade em todo o processo de comunicação.

&emsp;&emsp; A Figura 1 mostra o diagrama dos fluxos conversacionais, apresentando as intenções mapeadas, bem como os estados estabelecidos e o fluxo de ações a serem seguidas.


<div align="center">
  <strong>Figura 1</strong> – Diagrama de Fluxos Conversacionais
  <br>
  <img src="./img/fluxos.png" alt="Figura 1 – Diagrama de Fluxos Conversacionais" style="max-width: 80%;">
  <p style="font-size: 0.9em;"><strong>Fonte:</strong> Elaboração própria</p>
</div>
