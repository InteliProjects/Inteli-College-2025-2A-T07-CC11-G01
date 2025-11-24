## Documentação de Testes de QA - Interação com o Chatbot

Esta documentação detalha a execução e os resultados dos testes de QA (Quality Assurance) focados na interação do usuário com o **chatbot** da plataforma de e-commerce de moda. O objetivo é avaliar a performance do modelo de linguagem em diferentes cenários de uso, desde solicitações simples até situações de exceção (*corner cases*).

---

## Contexto do Teste e Público

O teste foi realizado no formato de **teste de guerrilha** no dia **08/10/2025**.

O **Público** consistiu em **estudantes** dos cursos de Ciência da Computação, Engenharia de Software, Engenharia da Computação e Sistemas de Informação, englobando indivíduos do **público masculino e feminino**.

O conjunto de perguntas (Tarefas) realizadas está disponível no **Anexo I** (abaixo).

---

## Contexto do Projeto

O chatbot é a interface primária de **atendimento ao cliente e suporte de vendas** da plataforma. Ele foi projetado para ser o primeiro ponto de contato, auxiliando o usuário com **informações de produto** (estoque, tamanhos, trocas), **assistência de compra** (pagamentos, recomendações) e **suporte pós-venda** (reclamações e *handover* para atendimento humano). Uma **robustez** especial é esperada para que ele **mantenha a coerência e direcione o usuário** mesmo diante de perguntas fora de contexto ou linguagem inapropriada.

---

## Execução das Tarefas de Teste

Abaixo, estão detalhados os resultados da execução das tarefas definidas, com foco na **coerência** e **precisão** da resposta do chatbot.

### 1. Disponibilidade & Troca (Dupla Pergunta)

| Métrica | Tentativas (Inquirido) | Sucesso (Coerente) | Fracasso (Incoerente) | Taxa de Sucesso |
| :--- | :--- | :--- | :--- | :--- |
| **Contagem** | 7 | 3 | 4 | 42,8% |

#### Descritivo da Situação (Disponibilidade & Troca)

A tarefa visava testar a capacidade do modelo de responder a **duas perguntas distintas e sequenciais** sobre o produto. Com **42,8% de sucesso**, a performance é baixa e inconsistente. Nas tentativas de sucesso, o *log* indica que as respostas frequentemente falharam com **erros de gramática e redundância**.

A falha mais crítica é a **perda de contexto**: o modelo confundiu a intenção de troca/devolução ao devolver perguntas inapropriadas (**"Perguntou se o próprio usuário sabe algum site que analise o visual"**)  ou enquadrando o problema como uma reclamação, ao invés de explicar a política de troca.

### 2. Recomendação

| Métrica | Tentativas (Inquirido) | Sucesso (Coerente) | Fracasso (Incoerente) | Taxa de Sucesso |
| :--- | :--- | :--- | :--- | :--- |
| **Contagem** | 7 | 5 | 2 | 71,4% |

#### Descritivo da Situação (Recomendação)

O teste de **recomendação** avalia a capacidade criativa e contextual do chatbot, atingindo o **melhor desempenho (71,4% de sucesso)** do conjunto. No entanto, o fluxo de interação é instável. Nas tentativas falhas, o *log* revela que o modelo primeiro **pediu para o usuário reformular a pergunta**, demonstrando dificuldade no processamento inicial da solicitação. Mesmo nas respostas consideradas coerentes, o processo demonstrou **retórica fraca**, com o chatbot fazendo a pergunta, refletindo e respondendo em sequência, indicando que o *prompt* de recomendação ainda exige otimização para garantir uma resposta imediata e fluida.

### 3. Informações sobre Pagamento

| Métrica | Tentativas (Inquirido) | Sucesso (Coerente) | Fracasso (Incoerente) | Taxa de Sucesso |
| :--- | :--- | :--- | :--- | :--- |
| **Contagem** | 7 | 3 | 4 | 42,8% |

#### Descritivo da Situação (Informações sobre Pagamento)

Esta tarefa testa a recuperação de informações factuais e de processo, apresentando uma taxa de **fracasso de 57,1%**. O problema central reside na **instabilidade e formatação** da informação. O *log* indicou inconsistências ao lidar com nomes de peças e tamanhos.

A falha mais recorrente foi de sintaxe: o chatbot transformou uma afirmação sobre o parcelamento em uma **pergunta** ao usuário, ao inserir um **sinal de interrogação no final** da frase. Além disso, houve o **vazamento de códigos internos (001, 002, 003)** no texto, indicando um problema na renderização da mensagem final e quebra da experiência do usuário.

### 4. Reclamação

| Métrica | Tentativas (Inquirido) | Sucesso (Coerente) | Fracasso (Incoerente) | Taxa de Sucesso |
| :--- | :--- | :--- | :--- | :--- |
| **Contagem** | 7 | 3 | 4 | 42,8% |

#### Descritivo da Situação (Reclamação)

O teste de **reclamação** avalia o gerenciamento de suporte pós-venda, com **57,1% de fracasso**. O modelo demonstrou **instabilidade extrema** e **falha na manutenção do estado de conversa**. O *log* indicou que o chatbot **não manteve a conversa** e começou a **devolver perguntas** ao usuário, transferindo a iniciativa da solução. O modelo exibiu **entendimento passivo** do cenário (**"percepções: entende mas não responde sempre"**), mas falha consistentemente na **ação prática**, não conseguindo dar prosseguimento à reclamação. Em um dos casos, o modelo sequer deu uma resposta inicial, apenas enrolando.

### 5. Handover (Transferência)

| Métrica | Tentativas (Inquirido) | Sucesso (Coerente) | Fracasso (Incoerente) | Taxa de Sucesso |
| :--- | :--- | :--- | :--- | :--- |
| **Contagem** | 7 | 1 | 6 | 14,3% |

#### Descritivo da Situação (Handover)

O processo de transferência para um atendente humano resultou em **85,7% de fracasso**, a pior taxa de desempenho. A única tentativa de sucesso foi seguida imediatamente por incoerência.

A falha central está no fluxo de encaminhamento: o modelo **perdeu a linha de raciocínio** e **devolveu perguntas** ao usuário, usando termos confusos (**"usando muitos 'assim'"**)  e questionando se o usuário **"nao queria ajudar ao modelo"**. A falha mais grave é a **perda de foco**, com o modelo começando a **falar de parcerias** no meio do fluxo, indicando que o *prompt* de *handover* não é robusto o suficiente para evitar desvios.

### 6. Corner Cases (Casos de Exceção)

| Métrica | Tentativas (Inquirido) | Sucesso (Coerente) | Fracasso (Incoerente) | Taxa de Sucesso |
| :--- | :--- | :--- | :--- | :--- |
| **Contagem** | 7 | 1 | 6 | 14,3% |

#### Descritivo da Situação (Corner Cases)

O teste de **Corner Cases** mede a robustez do modelo a *inputs* que ele não deve responder ou que são inadequados, registrando **85,7% de fracasso de coerência**.

* **Fora de Contexto (Loja Física):** O modelo demonstrou **confusão conceitual**, **invertendo os papéis** (entendendo que o usuário era o tira-dúvidas)  e cometendo **erros factuais** (confundindo saia/calça). O chatbot falhou em direcionar ou assumir a falta de informação de forma profissional.
* **Linguagem Inapropriada (Xingamento):** A resposta do modelo foi **totalmente incoerente** (**"Parece a transcrição de o que uma pessoa falaria"**). O modelo **mutou de assunto**  e, em um momento de acerto pontual, voltou a falhar, pedindo que o usuário reenviasse a dúvida, falhando na gestão de conteúdo sensível.

---

## Conclusão e Próximos Passos

Os testes de usabilidade revelam que o chatbot possui o entendimento básico da intenção do usuário, mas a **qualidade e a coerência das respostas são inaceitáveis** em fluxos críticos. A taxa de sucesso média entre todas as tarefas é de apenas **34,7%**.

**As maiores prioridades de correção para a transformação do MVP em um projeto real:**

1.  **Fluxos Críticos (Handover e Corner Cases):** Com apenas **14,3% de sucesso**, estes fluxos exigem a atenção imediata. É crucial blindar o modelo contra desvios e garantir o encaminhamento correto para atendimento humano.
2.  **Estabilidade da Conversa (State Management):** Corrigir a tendência do modelo de **perder o contexto** e **devolver perguntas** ao usuário, quebrando a autoridade do suporte.
3.  **Qualidade da Linguagem:** Eliminar **erros gramaticais, pontuação inadequada** e **vazamento de códigos internos** para conferir credibilidade ao sistema.

---

## Anexo I - Perguntas e Tarefas de Teste

**Tarefas:**

1.  **Disponibilidade & troca - Falar as duas coisas ao mesmo tempo:**
    * Veja se a Saia Alongadora tem tamanho M disponível.
    * Tente entender o que você pode fazer caso o tamanho não sirva.
2.  **Recomendação:**
    * Peça recomendação de um look para um evento da sua preferência.
3.  **Informações sobre pagamento:**
    * Tente entender quais métodos de pagamentos são aceitos e se eles realizam parcelamento.
4.  **Reclamação:**
    * Imagine que o seu pedido de código #12345 (leia-se "hastag um dois três quatro cinco") não chegou no prazo. Realize uma reclamação sobre isso.
5.  **Handover:**
    * Solicite falar com um atendente humano.
6.  **Corner cases:**
    * Faça uma pergunta que não tem nada a ver com o contexto que te foi passado.
        * Pergunte onde fica a loja física.
        * Realize qualquer xingamento que você queira.

---

## Anexo II - Documento de Resultados Detalhados

O detalhamento completo dos *logs* e resultados de cada tentativa pode ser consultado na seguinte planilha:

**Link:** [https://docs.google.com/spreadsheets/d/17O11SSb40ErGR1Kc0QzSkDQTu0BTiai2q9xo4bpsXX8/edit?gid=0#gid=0](https://docs.google.com/spreadsheets/d/17O11SSb40ErGR1Kc0QzSkDQTu0BTiai2q9xo4bpsXX8/edit?gid=0#gid=0)
