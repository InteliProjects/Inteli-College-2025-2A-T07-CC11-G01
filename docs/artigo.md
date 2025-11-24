# Sistema de Processamento de Linguagem Natural com IA Generativa

Autores: Drielly Santana Farias; Enzo Schiezaro Bressane; Ever Felliphe Sousa da Costa; Fernando Machado dos Santos; Gabriel Pelinsari Ribeiro; Heloisa Cavalcanti Oliveira; João Paulo da Silva; Maurício de Azevado Neto.

## Resumo

&emsp;&emsp; Este trabalho apresenta o desenvolvimento de um chatbot voltado para o atendimento de clientes, com base em mensagens reais entre consumidores e a empresa parceira. Inicialmente, os dados foram coletados, pré-processados e submetidos a uma análise exploratória que revelou padrões de comportamento, como maior interação em dias específicos e interesse recorrente em características de produtos. Também foi avaliado o tempo de resposta da empresa, evidenciando oportunidades de melhoria no acolhimento.

&emsp;&emsp; O pré-processamento incluiu normalização textual, tratamento de emojis, tokenização e lematização, além da extração de unigramas e bigramas. Posteriormente, realizou-se o mapeamento de intenções, classificando as mensagens em categorias como dúvidas de compra, reclamações e feedbacks positivos. Para representação dos textos, foram comparados métodos tradicionais (TF–IDF) e embeddings contextuais (BERTimbau e BERTugues), utilizados em diferentes pipelines de classificação, incluindo modelos lineares, Random Forest, CNN e fine-tuning completo de Transformers.

&emsp;&emsp; Os resultados apontam que modelos baseados em embeddings densos obtêm melhor desempenho em cenários de linguagem informal, especialmente com o BERTugues, enquanto o TF–IDF serviu como baseline eficiente. Por fim, o fine-tuning do modelo Mistral-7B, adaptado via LoRA e QLoRA, demonstrou viabilidade prática, especializando-se no estilo comunicativo da empresa parceira.



## 1. Introdução

&emsp;&emsp; O processamento de linguagem natural (PLN) consolidou-se como uma das áreas mais promissoras da inteligência artificial, permitindo que máquinas analisem e gerem comunicações de forma próxima à linguagem humana. Essa tecnologia possibilita avanços em aplicações diversas, como tradução automática, análise de sentimentos e sistemas de recomendação, sendo cada vez mais explorada em contextos de interação entre empresas e consumidores.

&emsp;&emsp; Estatísticas recentes apontam que 47% dos varejistas utilizam inteligência artificial e 56% das aplicações envolvem atendimento ao cliente por meio de chatbots. Contudo, apenas 20% dos consumidores alegam ter tido uma boa experiência ao interagir com um robô atendente (Exame, 2024). Isso evidencia o desafio de que, embora o mercado tenha avançado na adoção de soluções baseadas em IA, ainda há um déficit na qualidade desses processos em relação à experiência do usuário. Nesse cenário, a IA Generativa surge como um diferencial, pois permite não apenas interpretar intenções do usuário, mas também produzir respostas originais, criativas e contextualmente adequadas, elevando o nível de personalização nas interações automatizadas. Assim, a IA Generativa possibilita diálogos mais fluidos e humanizados, aproximando-se da experiência de uma conversa real.

&emsp;&emsp; Dessa forma, este trabalho propõe-se a desenvolver um *chatbot* capaz de oferecer um atendimento personalizado, humanizado e consultivo de forma automatizada e escalável, em parceria com uma empresa de *marketplace* com produtos de moda selecionados, sem comprometer a qualidade e a aproximação que são responsáveis por fidelizar os clientes. Neste contexto, serão alinhadas as características da solução com as necessidades da empresa parceira, evidenciando como a tecnologia pode escalar o atendimento sem abrir mão do cuidado individualizado, permitindo o aumento da conversão de vendas e a otimização do tempo da equipe, que poderá focar em casos mais complexos. Ademais, serão demonstrados a análise, a exploração e o tratamento de dados para a construção do sistema de processamento de linguagem natural, bem como os resultados obtidos.

## 2. Materiais e Métodos

### 2.1 Aquisição dos Dados

&emsp;&emsp;Os dados utilizados são mensagens trocadas entre clientes e a empresa parceira nas plataformas Instagram e WhatsApp. O arquivo foi fornecido pelo parceiro do projeto e continha as colunas: user, datetime, sender, message, contentType e origin. Outro dataset também foi enviado, com dados apenas de mensagens do Instagram, o qual continha as colunas user, datetime, sender, message, contentType e origin. O conjunto englobava tanto mensagens textuais enviadas por clientes e a organização quanto interações automáticas das plataformas, como reações a mensagens, anexos e compartilhamento de links. 

### 2.2 Análise Exploratória

&emsp;&emsp;Junto ao pré-processamento, foi realizada uma análise exploratória com o objetivo de identificar padrões e comportamentos dos clientes nas interações. Essa etapa envolveu a construção de gráficos para melhor entendimento dos dados, os quais serão apresentados a seguir.

&emsp;&emsp;Na Figura 1, apresenta-se a distribuição de mensagens por dia da semana na plataforma Whatsapp, permitindo identificar que segunda e terça são consistentemente os dias de maior interação.

<div align="center">
  <strong>Figura 1</strong> – Distribuição de mensagens por dia da semana no Whatsapp
  <br>
  <img src="./img/dist-msg.png" alt="Figura 1 – Distribuição de mensagens por dia da semana" style="max-width: 80%;">
  <p style="font-size: 0.9em;"><strong>Fonte:</strong> Elaboração própria</p>
</div>

&emsp;&emsp;As figuras 2 e 3 apresentam a ocorrência de termos de estilo/preferência, a partir da contagem de palavras-chave relacionadas a características de produtos ou serviços. Fica visível que os maiores interesses são em saber informações sobre tamanho, cor e medidas das roupas. 

<div align="center">
  <strong>Figura 2</strong> – Ocorrência de termos de estilo/preferência - Instagram
  <br>
  <img src="./img/estilo-ig.png" alt="Figura 2 – Ocorrência de termos de estilo/preferência" style="max-width: 80%;">
  <p style="font-size: 0.9em;"><strong>Fonte:</strong> Elaboração própria</p>
</div>

<div align="center">
  <strong>Figura 3</strong> – Ocorrência de termos de estilo/preferência - Whatsapp 
  <br>
  <img src="./img/estilo-wpp.png" alt="Figura 3 – Ocorrência de termos de estilo/preferência" style="max-width: 80%;">
  <p style="font-size: 0.9em;"><strong>Fonte:</strong> Elaboração própria</p>
</div>

&emsp;&emsp;A Figura 4 mostra a evolução do tempo de acolhimento, isto é, o intervalo entre a primeira mensagem do cliente e a resposta inicial da empresa parceira, considerando os seguintes valores para classificação:

- **Muito Rápido**: ≤30 minutos
- **Rápido**: 30 minutos - 2 horas  
- **Moderado**: 2 - 8 horas
- **Lento**: 8 - 24 horas
- **Muito Lento**: >24 horas

&emsp;&emsp;Através do gráfico, nota-se espaço para melhoria no atendimento, que em apenas 35% dos casos são rapidamente resolvidos.

<div align="center">
  <strong>Figura 4</strong> – Tempo de acolhimento
  <br>
  <img src="./img/acolhimento.png" alt="Figura 4 – Tempo de acolhimento ao longo do tempo" style="max-width: 80%;">
  <p style="font-size: 0.9em;"><strong>Fonte:</strong> Elaboração própria</p>
</div>

&emsp;&emsp;Por fim, a Figura 5 apresenta a quantidade de usuários únicos por plataforma, métrica que permite avaliar a relevância de cada canal para a empresa e mostrando que ambas são usadas quase em igual escala, mas com um leve destaque para o Instagram.

<div align="center">
  <strong>Figura 5</strong> – Usuários únicos por plataforma  
  <br>
  <img src="./img/usuarios-unicos.png" alt="Figura 5 – Usuários únicos por plataforma" style="max-width: 80%;">
  <p style="font-size: 0.9em;"><strong>Fonte:</strong> Elaboração própria</p>
</div>


### 2.3 Pipeline de Pré-processamento

&emsp;&emsp;Inicialmente, a coluna datetime foi convertida para o formato datetime do Pandas e foram descartadas as linhas contendo valores nulos nas colunas message e user; mensagens automáticas das plataformas, como indicações de anexos ('you sent an attachment') e reações ('curtiu uma mensagem'), foram substituídas por tags padronizadas, 'ANEXO' e 'REACAO', respectivamente; emojis nas mensagens foram convertidos para descrições textuais, para manter as informações semânticas.

&emsp;&emsp;Em seguida, os textos foram tokenizados (processo em que cada palavra se torna um item independente) e lematizados (redução das palavras à sua forma base ou de dicionário) utilizando a biblioteca spaCy com o modelo pré-treinado em português (pt_core_news_sm): sinais de pontuação e stopwords ("palavras vazias") foram removidos. Além disso, foram extraídos unigramas (tokens únicos) e bigramas (pares de tokens consecutivos). A Tabela 1 mostra o início do dataframe de bigramas, em ordem crescente e a Figura 6 apresenta um diagrama ilustrando as etapas do pré-processamento:
<div align="center">
<strong>Tabela 1</strong> – 20 bigramas mais frequentes

| bigrama             | frequencia |
|--------------------|------------|
| (tudo, bem)        | 375        |
| (bom, dia)         | 331        |
| (com, a)           | 215        |
| (que, você)        | 187        |
| (qualquer, coisa)  | 130        |
| (sigo, aqui)       | 122        |
| (o, que)           | 119        |
| (boa, tarde)       | 114        |
| (em, contato)      | 108        |
| (que, fazem)       | 100        |
| (para, o)          | 97         |
| (aqui, para)       | 95         |
| (aqui, é)          | 88         |
| (parte, da)        | 84         |
| (é, a)             | 83         |
| (a, ponta)         | 81         |
| (podem, ler)       | 80         |
| (ligações, são)    | 80         |
| (fazem, parte)     | 80         |
| (pessoas, que)     | 80         |

*Fonte:* Elaboração própria

 </div>

<div align="center">
  <strong>Figura 6</strong> – Pipeline de pré-processamento de mensagens
  <br>
  <img src="./img/pipeline.png" alt="Figura 6 – Etapas do pré-processamento" style="max-width: 80%;">
  <p style="font-size: 0.9em;"><strong>Fonte:</strong> Elaboração própria</p>
</div>


### 2.4 Resultados do Processamento

&emsp;&emsp;O processamento resultou em um dataset com as colunas limpas datetime, user, sender, texto_limpo, tokens, tokens_lematizados, contentType. Além disso, os bigramas permitiram observar padrões de comunicação como saudações recorrentes ("tudo bem", "bom dia"), conforme apresentado na Figura 7.

<div align="center">
  <strong>Figura 7</strong> – Os 10 bigramas mais comuns
  <br>
  <img src="./img/10bigramas.png" alt="Figura 7 – Os 10 bigramas mais comuns" style="max-width: 80%;">
  <p style="font-size: 0.9em;"><strong>Fonte:</strong> Elaboração própria</p>
</div>


### 2.5 Ferramentas Utilizadas

- *[Pandas](https://pandas.pydata.org/)* – manipulação de dados.  
- *[spaCy](https://spacy.io/)* – tokenização e lematização (modelo pt_core_news_sm).  
- *[emoji](https://pypi.org/project/emoji/)* – tratamento de emojis.  
- *[Python](https://www.python.org/)* – linguagem de programação. 

### 2.6 Mapeamento de Intenções

&emsp;&emsp;O mapeamento de intenções consiste em classificar as mensagens que os clientes da empresa parceira enviam, de acordo com o que eles querem ou o que a mensagem significa. Isso leva a uma melhor compreensão do comportamento dos clientes, percebendo padrões de comunicação e possibilitando uma aplicabilidade concisa dos dados na modelagem.

As intenções definidas foram:

- *Cumprimento*: qualquer tipo de saudação ou elogio.
- *Encerramento*: mensagens que indicam o final de uma conversa.
- *Dúvida_Compra*: perguntas relacionadas a qualquer período da jornada de compra do cliente.
- *Pedido_Sugestão*: solicitações de sugestões de roupas ou produtos.
- *Pedido_Parceria*: contatos B2B em busca de parcerias ou pessoas interessadas em fazer parte da equipe.
- *Reclamação*: diferentes tipos de queixas ou problemas relatados pelo cliente.
- *Intenção_Irrelevante*: mensagens sem significado relevante para o estudo ou cujo conteúdo não está claro.
- *Intenção_Compra*: demonstrações de interesse em realizar uma compra.
- *Pedido_Mídia*: solicitações relacionadas a tipos de mídia, materiais ou conteúdo.
- *Feedback_Positivo*: mensagens nas quais o cliente demonstra satisfação com algum serviço ou produto.

&emsp;&emsp;O processo de classificação das mensagens em cada categoria foi realizado com apoio de ferramentas de IAs e revisado manualmente por todos os integrantes do grupo. Ao todo, foram classificadas 900 mensagens para uso posterior no treinamento do modelo.


### 2.7 Modelos de Embeddings e Tokenização

&emsp;&emsp;Após o pré-processamento e limpeza dos textos (remoção de HTML, normalização de acentuação, lowercasing quando aplicável, remoção/mascaramento de URLs e números, tratamento de emojis e marcação de entidades), avaliou-se duas abordagens complementares para converter texto em representações numéricas destinadas ao classificador de intenções do chatbot: (i) vetores esparsos tradicionais (TF–IDF) e (ii) embeddings densos e contextuais derivados de modelos Transformer (BERT e variantes pré-treinadas em português).

#### 2.7.1 TF–IDF (vetores esparsos)

&emsp;&emsp;O **Term Frequency–Inverse Document Frequency (TF–IDF)** é uma técnica clássica de representação vetorial em PLN que pondera a importância de um termo \(t\) em um documento \(d\) considerando sua frequência no documento e sua raridade no corpus. Utilizamos a forma normalizada de TF e uma versão suavizada de IDF:

$$
\text{TF–IDF}(t,d) = \text{TF}(t,d)\cdot\text{IDF}(t)
$$

onde

$$
\text{TF}(t,d) = \frac{f_{t,d}}{\sum_{t'\in d} f_{t',d}},\qquad
\text{IDF}(t) = \log\left(\frac{N}{1+\text{DF}(t)}\right)
$$

- $f_{t,d}$: frequência absoluta do termo \(t\) em \(d\).  
- $N$: número total de documentos no corpus.  
- $\text{DF}(t)$: número de documentos que contêm \(t\).

&emsp;&emsp;Termos frequentes em um documento, mas raros no corpus, recebem maior peso, o que torna TF–IDF um baseline interpretável e computacionalmente eficiente para classificação de texto (SALTON; BUCKLEY, 1988). 



#### 2.7.2 Embeddings densos contextuais (BERT)

&emsp;&emsp;Para representar contexto e polissemia utilizamos o **BERT (Bidirectional Encoder Representations from Transformers)** (DEVLIN et al., 2019), que estima representações contextuais bidirecionais por meio da arquitetura Transformer (VASWANI et al., 2017). O mecanismo de atenção empregado é:

$$
\text{Attention}(Q,K,V) = \text{softmax}\left(\frac{QK^\top}{\sqrt{d_k}}\right)V,
$$

onde \(Q,K,V\) são projeções de *queries*, *keys* e *values* a partir dos embeddings de entrada, e \(d_k\) é a dimensão das keys.

&emsp;&emsp;O pré-treinamento do BERT envolve, tipicamente, duas tarefas principais:
1. **Masked Language Modeling (MLM):** prever tokens mascarados no contexto.  
2. **Next Sentence Prediction (NSP):** decidir se uma sentença B segue logicamente a sentença A (presente no BERT original).

&emsp;&emsp;As representações extraídas do BERT podem ser usadas de formas distintas: usar o vetor do token `[CLS]` como embedding de sentença, aplicar *mean pooling* sobre tokens válidos, concatenar médias de camadas finais, ou realizar fine-tuning end-to-end com uma cabeça de classificação.


##### 2.7.2.1 BERTimbau

&emsp;&emsp;O **BERTimbau** (SOUZA; NOGUEIRA; LOTUFO, 2020) é uma versão monolíngue do BERT pré-treinada especificamente para o português brasileiro. Seu pré-treinamento foi realizado majoritariamente sobre o **Corpus BrWaC** (Brazilian Web as Corpus), complementado por textos da Wikipedia e outros repositórios, fornecendo ampla cobertura para linguagem formal e textos jornalísticos (≈3,7 bilhões de palavras no corpus original).

&emsp;&emsp;Características relevantes para o uso em classificação de intenções:
- **Arquitetura:** Transformer bidirecional idêntico ao BERT original; pré-treinamento com MLM e NSP.  
- **Tokenização:** WordPiece tokenization com vocabulário construído a partir de corpora formais em PT-BR; minimiza OOV em textos formais, mas tende a fragmentar palavras ou gírias encontradas em linguagem muito informal.  
- **Aplicação:** excelente desempenho em tarefas que lidam com texto escrito e mais formal (e.g., NER, STS, RTE) quando comparado a modelos multilíngues.

&emsp;&emsp;A escolha do BERTimbau visa aproveitar representações robustas e específicas do português padrão, particularmente úteis quando o domínio do problema contém linguagem estruturada.

##### 2.7.2.2 BERTugues

&emsp;&emsp;O **BERTugues** (ZAGO; PEDOTTI, 2024) compartilha a arquitetura do BERT, mas o seu pré-treinamento foi concebido para **cobertura multidomínio** e maior robustez a variantes regionais e linguagem informal (redes sociais, blogs, chats, artigos). As diferenças práticas em relação ao BERTimbau incluem:

- **Corpus:** inclusão deliberada de textos informais (tweets, posts, comentários) além de textos formais, ampliando a variedade léxica e ortográfica.  
- **Vocabulário / tokenização:** também baseado em WordPiece, mas com vocabulário construído para reduzir a fragmentação de itens coloquiais, gírias, abreviações e emojis — resultando em menor número médio de subtokens por entrada em textos informais.  
- **Objetivo prático:** melhor desempenho em dados curtos, ruidosos ou coloquiais; indicado para aplicações de diálogo e redes sociais.

&emsp;&emsp;Em suma, BERTimbau tende a privilegiar precisão em textos formais; BERTugues é projetado para maior robustez em cenários de alto ruído lexical. A escolha entre eles deve considerar o domínio dos dados da aplicação (formal vs. informal) e o custo computacional associado ao fine-tuning.

### 2.8 Modelos de classificação de intenção

&emsp;&emsp;Para a tarefa de **classificação de intenções** construímos e avaliamos pipelines que combinam diferentes representações textuais com classificadores de complexidade e natureza distintas. O objetivo foi comparar abordagens tradicionais (representações esparsas + modelos lineares), métodos híbridos (BERT como extrator de características + classificador clássico/NN) e soluções end-to-end (fine-tuning do Transformer).

&emsp;&emsp;As abordagens testadas foram:

- **TF-IDF + LinearSVC:** baseline eficiente e interpretável, baseado em vetores esparsos e SVM linear (sem fine-tuning de representações).  
- **BERTimbau + BertForSequenceClassification:** fine-tuning end-to-end com a cabeça de classificação do BERT (camada linear sobre `[CLS]`), atualizando todos os parâmetros do modelo.  
- **BERTugues — três estratégias:**  
  1. **[CLS] + Random Forest:** usar o embedding do token `[CLS]` como representação fixa de sentença e treinar um Random Forest (estratégia híbrida, sem fine-tuning).  
  2. **Embeddings de tokens + CNN:** extrair embeddings token-level com BERTugues (BERT congelado) e aplicar uma CNN sobre a sequência de embeddings para capturar padrões locais e n-gramas semânticos.  
  3. **BertForSequenceClassification (fine-tuning):** mesma estratégia do BERTimbau, mas com backbone BERTugues, explorando o vocabulário e o pré-treino multidomínio.

&emsp;&emsp;Essas alternativas permitem comparar: (i) representações estáticas vs. contextualizadas; (ii) fine-tuning completo vs. uso como extrator de features; (iii) impacto do vocabulário/tokenização a partir de diferentes pre-trainings.

#### 2.8.1 TF-IDF + LinearSVC

&emsp;&emsp;Nesta abordagem, os textos foram representados utilizando a vetorização **TF-IDF** (Term Frequency–Inverse Document Frequency), considerando uni e bigramas para capturar relações entre palavras adjacentes. Após a vetorização, foi utilizado o **LinearSVC** (Linear Support Vector Classification), uma variante do **SVM** (Support Vector Machine) com kernel linear. Esse modelo é eficiente para problemas de alta dimensionalidade, como vetores esparsos de texto, e serve como **baseline** para comparação com modelos baseados em embeddings contextualizados. 

#### 2.8.2 BERTimbau + BertForSequenceClassification

&emsp;&emsp;Procedimento: fine-tuning do BERTimbau com `BertForSequenceClassification`. A cabeça adicionada consiste em uma camada linear sobre o embedding `[CLS]` seguida de softmax. Otimizamos o modelo (ex.: learning rate baixo para parâmetros do Transformer, taxa maior para a cabeça) e monitoramos métricas como F1-macro e perda de validação para evitar overfitting.

#### 2.8.3 BERTugues + BertForSequenceClassification

&emsp;&emsp;Idêntico ao procedimento de 2.8.2, porém com backbone BERTugues. Espera-se vantagem em cenários de linguagem informal ou ruídosa devido ao pré-treino multidomínio do BERTugues (ZAGO; PEDOTTI, 2024).


#### 2.8.4 BERTugues + CNN

&emsp;&emsp;**Procedimento:** A arquitetura proposta combina embeddings contextuais obtidos a partir do modelo BERTugues com uma camada convolucional 1D para captura de padrões locais. Inicialmente, são extraídos embeddings em nível de token utilizando BERTugues com pesos congelados, evitando o custo de fine-tuning completo. Em seguida, empilham-se camadas de convolução 1D com filtros de diferentes tamanhos (por exemplo, 3, 4 e 5), seguidas por operações de *max pooling* para redução dimensional e camadas densas para classificação.

&emsp;&emsp;O uso de convoluções sobre embeddings contextualizados permite explorar padrões n-gram implícitos em representações semânticas, preservando dependências locais importantes para a tarefa de classificação. Essa abordagem é inspirada nos princípios descritos por Amin e Nadeem (2018), em que a CNN é aplicada sobre matrizes de embeddings para capturar características discriminativas em tarefas de classificação textual, utilizando filtros com múltiplos tamanhos para maior cobertura semântica e pooling para selecionar as características mais relevantes. Assim, a combinação com BERTugues potencializa a representação linguística, enquanto a CNN adiciona capacidade de extração de padrões estruturais de forma eficiente, mantendo o custo computacional em nível intermediário. Abaixo temos uma imagem que representa a rede utilizada:

<div align="center">
  <strong>Figura 8</strong> –  CNN para texto utilizada 
  <br>
  <img src="./img/CNN_text.jpg" alt="Figura 8 – CNN para texto utilizada " style="max-width: 80%;">
  <p style="font-size: 0.9em;"><strong>Fonte:</strong> Elaboração Própria </p>
</div>

#### 2.8.5 BERTugues + Random Forest

&emsp;&emsp;Procedimento: extrair o embedding de sentença `[CLS]` do BERTugues, normalizar/transformar conforme necessário e treinar um Random Forest como classificador final. Essa solução híbrida é simples de treinar e interpretável em termos de importância de features, sendo útil quando recursos para fine-tuning são limitados.



**Resumo comparativo dos modelos:**

| Abordagem                              | Representação                 | Classificador                         | Fine-tuning do Transformer |
|---------------------------------------|-------------------------------|--------------------------------------|----------------------------|
| TF-IDF + LinearSVC                    | Vetor esparso TF-IDF          | LinearSVC (SVM linear)               | Não                        |
| BERTimbau + BertForSequenceClassification | Embedding contextualizado  | BertForSequenceClassification        | Sim                        |
| BERTugues + BertForSequenceClassification | Embedding contextualizado | BertForSequenceClassification        | Sim                        |
| BERTugues + CNN                       | Embeddings token-level        | CNN sobre sequência de embeddings    | Parcial (BERT congelado)   |
| BERTugues + Random Forest             | Embedding `[CLS]`             | Random Forest                        | Não                        |


### 2.9 Fine-tuning do Modelo de Linguagem  

#### 2.9.1 Mistral-7B-Instruct-v0.2

&emsp;&emsp;Após o pré-processamento e mapeamento de intenções, foi realizada a etapa de ajuste fino (*fine-tuning*) de um modelo de linguagem, com o objetivo de especializá-lo na linguagem e estilo usado pela Curadoria durante os atendimentos *online*.

&emsp;&emsp;O modelo base escolhido foi o **Mistral-7B-Instruct-v0.2**, disponibilizado pelo Hugging Face, um LLM de 7 bilhões de parâmetros otimizado para instruções e diálogos. Para viabilizar o treinamento em ambiente com recursos computacionais limitados (Google Colab A100), foi usada a técnica de Low-Rank Adaptation (LoRA), que permite adaptar o modelo sem necessidade de atualizar todos os parâmetros originais.  

&emsp;&emsp;O dataset utilizado nessa etapa foi estruturado em formato **JSONL**, contendo pares de *prompt* (mensagem do cliente) e *completion* (resposta esperada do assistente). A tokenização foi realizada com o `AutoTokenizer` do modelo, definindo comprimento máximo de 256 tokens.  

&emsp;&emsp;O modelo foi carregado em FP16 (16-bit floating point), formato que reduz o consumo de memória e acelera o treinamento sem comprometer de forma significativa a performance. Em seguida, o LoRA foi configurado com os seguintes hiperparâmetros:  

- **Rank (r):** 8  
- **Fator de escalonamento (α):** 16
- **Dropout:** 0,05  
- **Camadas-alvo:** projeções de consultas e valores (*q_proj* e *v_proj*)  

&emsp;&emsp;O treinamento supervisionado foi conduzido por 3 épocas, com *batch size* efetivo de 16 (via *gradient accumulation*), taxa de aprendizado de $$\(2 \times 10^{-4}\)$$, e precisão mista (*mixed precision training*). Durante o processo, foram salvos *checkpoints* periódicos no Google Drive.  

&emsp;&emsp;Finalizado o treinamento, o modelo foi publicado no Hugging Face Hub, através do endereço https://huggingface.co/Dri262626/mistral_curadobia, permitindo o uso para público.


#### 2.9.2 QLoRA

&emsp;&emsp; O *fine-tuning* é o processo de adaptar um modelo de linguagem previamente treiando a um domínio ou tarefa específica, ajustando seus parâmetros de forma direcionada. Esse procedimento permite aproveitar o conhecimento geral já adquirido pelo modelo em grandes volumes de dados e especialiá-lo para necessidades particulares. Nesse contexto, o avanço dos Modelos de Linguagem de Grande Escala (LLMs) tem possibilitado aplicações em diversos domínios, mas o custo de treinamento completo desses modelos inviabiliza seu uso em contextos específicos. Para contornar isso, técnicas de *fine-tuning* como o QLoRA foram implementadas.
Essa técnica permite realizar fine-tuning de grandes modelos de linguagem por meio da combinação de quantização em 4 bits e adaptação de baixa-rank (LoRA). Essa abordagem reduz significativamente o uso de memória de GPU, mantendo desempenho competitivo em comparação ao fine-tuning completo. Na prática, o modelo-base é carregado em formato quantizado e apenas um conjunto reduzido de parâmetros adicionais é treinado

&emsp;&emsp;Cada transcrição foi segmentada em blocos de até **520 tokens**, respeitando os limites de contexto do modelo. Para cada segmento, estruturou-se um par *instrução–resposta*, no qual a instrução solicitava dicas de moda relacionadas ao tema do vídeo, e a resposta correspondia ao conteúdo segmentado. Assim, o conjunto de dados resultou em pares de treino no estilo instrucional. O corpus final foi dividido em **90% para treino** e **10% para validação**; os textos foram tokenizados e organizados em blocos de até **1024 tokens**, de forma a otimizar o treinamento.  

&emsp;&emsp;O modelo-base foi carregado com quantização de 4 bits utilizando a configuração **BitsAndBytes** (nf4, *double quantization*, bfloat16/float16), reduzindo o uso de memória sem comprometer o desempenho. Para o fine-tuning, aplicou-se **LoRA** com configuração `r=16`, `α=32`, *dropout* de 0,05, atuando nos módulos de projeção da atenção e feedforward. O modelo foi preparado com a biblioteca **PEFT**, possibilitando treinamento eficiente em GPU com memória reduzida.  

&emsp;&emsp;O objetivo final foi especializar o modelo para gerar dicas de moda em português com o estilo de fala da empresa parceira, adaptadas ao conteúdo das transcrições utilizadas. No notebook [Fine-tuning QLoRA.ipynb](../notebooks/Sprint%203/Fine-tuning%20QLoRA.ipynb), é possível observar os passos explicados anteriormente.

#### 2.9.3 Coleta e Transcrição de Conteúdo do Canal da Bia

&emsp;&emsp;A coleta dos dados utilizados foi realizada a partir do [Canal da Bia](https://youtube.com/roupadepadoca), focado em dicas de moda. Inicialmente, foi feita uma curadoria manual para garantir a relevância do material. Nessa etapa, foram excluídos vídeos que tratavam de tendências de anos específicos, conteúdos sobre peças que não estão disponíveis no site Curadobia e colaborações com marcas descontinuadas. Após esse processo, obteve-se uma lista final de **82 vídeos**, disponibilizada em um arquivo CSV.  

&emsp;&emsp;A partir dessa lista, os áudios foram baixados em formato `.m4a` e processados com o modelo **Whisper large-v3**, configurado para o idioma português e com suporte a GPU quando disponível. O procedimento de transcrição gerou dois formatos de saída: legendas sincronizadas (`.srt`) e texto contínuo (`.txt`).  

&emsp;&emsp;Por fim, os arquivos `.srt` foram descartados, mantendo-se apenas os `.txt`, que foram organizados em um arquivo `.zip` para facilitar o uso nas etapas seguintes do projeto. Dessa forma, obteve-se um conjunto adequado para o *fine-tuning* do modelo de linguagem.  Os passos descritos podem ser observados em [TranscricoesBia.ipynb](../notebooks/Sprint%203/TranscricoesBia.ipynb).


## 3. Trabalhos Relacionados

&emsp;&emsp;Esta seção reúne estudos e referências que fundamentam o desenvolvimento do chatbot proposto, destacando contribuições teóricas e práticas relevantes para o uso de Processamento de Linguagem Natural (PLN) e Inteligência Artificial em ambientes de atendimento automatizado. A busca bibliográfica foi realizada em diferentes bases de dados, a partir de queries específicas relacionadas ao tema. A Tabela 2 apresenta as consultas realizadas, as referências selecionadas e um *benchmark* comparativo entre os trabalhos.

<div align="center">
<strong>Tabela 2</strong> – Benchmark Comparativo

| **Base de Dados**  | **Query Utilizada**    | **Referência Selecionada**   | **Benchmark/Comparação**  
| ----------------------------------------------------- | ----------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Biblioteca Digital de Trabalhos Acadêmicos da USP** | "processamento de linguagem natural", "chatbot", "sistemas de recomendação" | SAITO, Marcos Felipe. *Processamento Natural de Linguagem: Sistema de Recomendações e Explicações*. 2020. Trabalho de Conclusão de Curso (Graduação em Sistemas de Informação) – Escola de Artes, Ciências e Humanidades, Universidade de São Paulo, São Paulo, 2020. Acesso em: 17 ago. 2025. | **Ponto forte:** foco em personalização por meio de perfis e personas, trazendo recomendações integradas ao chatbot. **Limitação:** estudo de caso acadêmico, sem validação em larga escala.                                |
| **IEEE Xplore**                                       | "chatbot implementation", "deep neural networks"                              | HUSSAIN, A.; NURUZZAMAN, M. *A Survey on Chatbot Implementation in Customer Service Industry through Deep Neural Networks*. 2018.                                                                                                                                                              | **Ponto forte:** visão abrangente sobre evolução de chatbots e categorias de implementação. **Limitação:** tecnologias discutidas são de 2018, não contemplando avanços recentes em IA generativa.                          |
| **SpringerLink / Scopus**                             | "NLP-based chat platforms", "architecture" frameworks"                    | CHAURASIA, S. et al. *NLP-Based Chat Platforms: Architectures, Frameworks, and Practical Implications*. 2023.                                                                                                                                                                                  | **Ponto forte:** análise atualizada sobre arquiteturas (NLU, NLG, gestão de diálogo) e frameworks híbridos (retrieval + LLMs). **Limitação:** discussão ampla, sem aplicação específica no domínio de marketplaces de moda. |

*Fonte:* Elaboração própria

</div>


### 3.1 A Survey on Chatbot Implementation in Customer Service Industry through Deep Neural Networks

&emsp;&emsp;Hussain e Nuruzzaman (2018) descrevem a evolução do uso da Inteligência Artificial como ferramenta automatizada de atendimento ao cliente. Inicialmente, são descritas as limitações de chatbots tradicionais para atendimento, que apresentam dificuldade de interpretação de semântica, análise de sentimento e incorporação de tom de voz humanizado. Além disso, esses chatbots dependem de regras pré-programadas, e não são capazes de atuar fora desse escopo definido. Já na implementação de chatbots com IA, a disponibilidade 24/7, a falta de necessidade de interface humana e compreensão de contexto são descritas como seus principais ganhos em relação à abordagem tradicional. Esses benefícios resultam em um ganho significativo na satisfação do cliente, garantindo uma resposta mais rápida e eficiente, possivelmente garantindo a sua retenção na empresa. 

&emsp;&emsp;Visando alcançar essa maior satisfação, o chatbot deve ser implementado de acordo com o seu caso de uso. O texto destaca os quatro principais tipos de implementação de chatbots: Goal-based, Knowledge-based, Service-based, Response Generated-based (Baseado em objetivos, Baseado em conhecimento, Baseado em serviços e Baseado em respostas generativas, respectivamente, em tradução livre). Cada uma dessas implementações apresenta um escopo bem definido e um objetivo a ser alcançado, o qual deve estar intrinsecamente alinhado às regras de negócios da empresa a implementá-lo. No contexto do parceiro de projeto, o mais adequado é o Service-based, cujo principal objetivo é oferecer facilidades para o cliente, permitindo respostas rápidas e corretas para sanar suas dúvidas e necessidades. 

&emsp;&emsp;Além disso, o autor exemplifica essas categorias trazendo implementações estado da arte de diferentes modelos de Chatbot, trazendo modelos como o Elizabot, desenvolvido pelo MIT e o IBM Watson, desenvolvido pela IBM. Esses modelos são contextualizados de acordo com a necessidade específica da empresa ou da instituição e questão, assim como o seu objetivo e a sua perfomance diante disso. A fim de comparação, o autor também elenca as principais capacidades e limitações dos chatbots dentro de seus contextos específicos. Ainda que o desenvolvimento dos modelos apresente grande potencial, ainda existem pontos de melhorias que podem ser abordados para tornar a experiência do usuário ainda melhor. Em especial, no contexto do parceiro, a dificuldade de análise de sentimentos e a limitação da implementação do tom de voz da marca se colocam como uma notável barreira, que pode afetar a forma como o cliente se relaciona com o chatbot.


### 3.2 Conversational AI unleashed: A comprehensive review of NLP-powered chatbot platforms

&emsp;&emsp;Segundo Chaurasia et al. (2023), que realizaram uma revisão das aplicações de plataformas de chatbots baseadas em PLN (NLP-Based Chat Platforms), explorando desde as arquiteturas e fundamentos que possibilitam tais tecnologias até os efeitos e implicações dessas tecnologias em diversos campos. Os autores apresentam uma visão abrangente sobre as arquiteturas intrínsecas desses sistemas, presentes em qualquer chatbot do tipo, discutem as diferentes metodologias e frameworks utilizados para a construção dessas plataformas, passam pelas tecnologias que permitem sua criação e finalizam com uma análise do impacto dessas tecnologias em âmbito prático e ético nas mais diversas áreas, bem como os desafios a serem enfrentados em sua implementação.

 &emsp;&emsp;De acordo com os autores, os sistemas são divididos em três componentes principais: primeiro, o entendimento de linguagem (NLU), que busca compreender o input do usuário e extrair informações relevantes; em seguida, a gestão do diálogo, responsável por administrar os fluxos conversacionais, lidar com a preservação do contexto e permitir interações contínuas, armazenando dados para consultas futuras; por fim, a geração de linguagem natural (NLG), que tem como objetivo emular a linguagem humana, mantendo fluidez e coerência nas respostas.

&emsp;&emsp;Sobre os tipos de metodologias empregadas na construção desses sistemas, o trabalho classificou três principais frameworks. O primeiro é o sistema baseado em regras (Rule-Based Systems), que funciona a partir de regras pré-definidas, seja por semelhança sintática ou outro método, sendo capaz de acionar uma resposta para a interação do usuário. Esse sistema provê um alto grau de controle e determinismo na experiência conversacional, mas carece de flexibilidade, não se adaptando a perguntas mais complexas. A segunda metodologia é a generativa (Generative Models), que utiliza técnicas de machine learning para gerar respostas mais dinâmicas e acuradas a partir do input do usuário. Abrange modelos seq2seq, que buscam prever uma sequência com base em outra (pergunta do usuário), bem como técnicas inspiradas em GPT (Generative Pre-trained Transformer), que aproveitam o contexto para gerar respostas mais naturais. A terceira metodologia é a de recuperação de dados (Retrieval-Based Methods), que busca fornecer respostas mais precisas a partir de uma base pré-definida, utilizando medidas de similaridade para recuperar a mais adequada. Além disso, podem ser aplicadas arquiteturas híbridas, que combinam grandes modelos de linguagem com recuperação de informações em bases de dados, permitindo respostas mais contextualizadas, versáteis e flexíveis.

 &emsp;&emsp;Os autores também discutem os alicerces que possibilitam a existência desses sistemas, como: modelos de linguagem pré-treinados, que permitem o uso de grandes corpora já ajustados para domínios específicos; o entendimento semântico, que utiliza tecnologias como NER (Named Entity Recognition) para identificar entidades em textos, como nomes, datas e endereços; e a gestão de diálogo, que se apoia em técnicas como fusão de contexto, redes de memória e embeddings, possibilitando interações mais longas e significativas, reduzindo repetições e evitando a perda de informações relevantes.

 &emsp;&emsp;Ademais, os autores apresentam reflexões sobre os impactos éticos e desafios do campo: desde a mitigação de vieses nos dados de treinamento, que podem resultar em respostas discriminatórias ou prejudiciais, até impactos sociais, como a perda de empregos em setores que adotam essas técnicas para automação de processos, como é o caso das indústrias de serviços e atendimento ao cliente. Além desses dilemas éticos, existem também desafios técnicos, como as variações linguísticas presentes nos inputs dos usuários — gírias, coloquialismos e regionalismos podem afetar o desempenho do chatbot, exigindo o desenvolvimento de modelos mais robustos, que não dependam apenas da norma-padrão. Outro desafio é a compreensão de nuances sutis, como sarcasmo, referências culturais e significados dependentes de contexto, que ainda apresentam dificuldades para os sistemas em identificar corretamente tons emocionais ou sentimentos implícitos nos diálogos.

### 3.3 Processamento Natural de Linguagem: Sistema de Recomendações e Explicações

&emsp;&emsp;Segundo Saito (2020), a aplicação de técnicas de Natural Language Processing (NLP) pode ser utilizada na construção de sistemas de recomendação integrados a chatbots. O autor destaca os desafios de fornecer respostas relevantes e explicativas em interações automáticas, considerando a necessidade de compreensão de contexto e de manutenção da coerência no diálogo. Para tanto, propõe-se a utilização de modelos capazes de compreender intenções do usuário e associá-las a respostas mais adequadas, superando limitações de abordagens tradicionais baseadas apenas em regras pré-programadas.

&emsp;&emsp;Entre os pontos centrais do trabalho, ressalta-se a preocupação em alinhar a experiência de interação com as características do público-alvo, por meio da definição de perfis e personas. Essa abordagem visa oferecer não apenas informações corretas, mas também uma comunicação personalizada, consultiva e próxima, característica essencial em ambientes de atendimento digital. No contexto do parceiro de projeto, tal perspectiva se mostra particularmente relevante, uma vez que possibilita estruturar fluxos conversacionais que preservam o tom de voz da marca, que garante maior engajamento e satisfação do cliente. Além disso, o artigo fornece fundamentos teóricos e exemplos práticos que podem orientar o desenvolvimento do chatbot, o que contribui para a construção de um sistema mais eficiente, humanizado e alinhado às necessidades do negócio.

## 4. Resultados

&emsp;&emsp;O modelo selecionado para a tarefa de classificação de intenções foi uma arquitetura híbrida CNN + BERTugues com o encoder congelado. Nessa configuração, o BERTugues — um transformer pré-treinado em português — é utilizado como extrator fixo de embeddings contextuais, enquanto uma cabeça convolucional com filtros de larguras distintas (capturando padrões locais equivalentes a n-gramas) seguida de max-pooling e camada totalmente conectada realiza a discriminação das classes. Essa escolha equilibra capacidade de representação semântica e robustez a variações lexicais típicas de mensagens curtas (saudações, dúvidas de tamanho/cor, termos de pagamento), o que ajuda a mitigar o risco de overfitting diante do volume de dados disponível e reduzir diretamente o custo de treinamento e inferência.

&emsp;&emsp;No conjunto de teste, o CNN + BERTugues alcançou accuracy de 0,85, superando as alternativas avaliadas, a saber: BERTimbau fine-tuned (0,84), BERTugues fine-tuned (0,83), LinearSVC + TF-IDF (0,80) e Random Forest sobre embeddings do BERTugues (0,75). Os erros residuais concentram-se em mensagens muito curtas ou ambíguas e em variações de vocabulário associadas a Reclamação. Em síntese, os resultados corroboram a adequação da combinação “semântica contextual + padrões locais” do modelo escolhido ao domínio conversacional analisado.

![alt text](img/results.png)

### 4.1 BERTimbau SequenceClassification

&emsp;&emsp;Foi empregado o BERTimbau em configuração SequenceClassification com fine-tuning integral e camada linear para 11 rótulos; no teste, o modelo atingiu accuracy = 0,814 e macro-F1 = 0,814. O desempenho foi melhor nas classes mais formulaicas (cumprimento, encerramento) e nas categorias com vocabulário bem definido (pedido_sugestao, reclamacao), enquanto as maiores confusões ocorreram entre duvida_compra e intencao_compra — intenções vizinhas no fluxo de compra — e em classes de baixo suporte (ex.: pedido_midia). A matriz de confusão confirma esse padrão e indica espaço para reforçar sinais locais ou regras de desambiguação nessas fronteiras.

![alt text](img/bertimbausc.png)

### 4.2 CNN + BERTugues

&emsp;&emsp;Na configuração CNN + BERTugues (encoder congelado como extrator de embeddings e cabeça convolucional com filtros de larguras distintas seguida de max-pooling e camada totalmente conectada), o modelo obteve no teste accuracy = 0,85, macro-F1 = 0,79 e weighted-F1 = 0,84 (n = 882). Os melhores F1 ocorreram em pedido_sugestao (0,97), pedido_parceria (0,98), duvida_troca (0,93), encerramento (0,90) e cumprimento (0,90), com desempenho ainda robusto em reclamacao (0,87), intencao_irrelevante (0,85), duvida_compra (0,83) e elogio (0,82). As menores métricas concentraram-se em intencao_compra (0,62) e pedido_midia (0,00; support = 15). A matriz de confusão indica sobreposição principalmente entre duvida_compra e intencao_compra e perdas residuais em classes de baixo suporte, enquanto categorias mais formulaicas e B2B aparecem bem separadas — resultado consistente com a hipótese de que a combinação de semântica contextual (BERTugues) e padrões locais (CNN) beneficia a classificação no domínio conversacional analisado.

![alt text](img/cnnbertugues.png)

### 4.3 Bertugues SequenceClassification

&emsp;&emsp;Na configuração SequenceClassification com fine-tuning integral e cabeça linear para 11 classes, o BERTugues obteve no teste accuracy = 0,84, macro-F1 = 0,84 e weighted-F1 = 0,84 (n = 882). Destacaram-se pedido_sugestao (F1 = 0,95), reclamacao (= 0,91), encerramento (= 0,88), intencao_irrelevante (= 0,86), elogio (= 0,85) e cumprimento (= 0,84); desempenhos intermediários surgem em duvida_compra (= 0,80) e duvida_troca (= 0,77). Os menores valores concentram-se em intencao_compra (= 0,68), com sobreposição evidente com duvida_compra na matriz de confusão (trocas em ambas as direções), além de efeitos de baixo suporte em pedido_midia (ainda assim com F1 = 0,83) e pedido_parceria (= 0,83). Em conjunto, o modelo apresenta desempenho consistente, mas sensível às fronteiras semânticas entre estágios da jornada de compra e às classes menos frequentes.

![alt text](img/bertuguessc.png)

### 4.4 RF + BERTugues

&emsp;&emsp;Na variante RF + BERTugues, foram usados embeddings fixos do BERTugues como entrada para uma Random Forest. No teste, o modelo atingiu accuracy = 0,759, macro-F1 = 0,728 e weighted-F1 = 0,746 (n=882). O desempenho foi satisfatório em pedido_parceria (F1 = 0,875), pedido_sugestao (0,857), reclamacao (0,814) e cumprimento (0,815). Houve recall alto em duvida_compra (0,903) porém com precisão baixa (0,673), indicando tendência a superpredizer essa classe. As piores métricas concentram-se em intencao_compra (F1 = 0,430. recall = 0,295), pedido_midia (0,545. recall = 0,375) e elogio (0,615). A matriz de confusão confirma transferência de intencao_compra para duvida_compra (35 casos) e perdas em classes de menor suporte. Em síntese, o ensemble de árvores subaproveita a estrutura contínua dos vetores densos, ficando aquém das abordagens lineares/neurais. Técnicas como calibração, class weights e/ou redução de dimensionalidade podem mitigar parte desse viés, mas não superaram as arquiteturas baseadas em Transformers/CNN.

![alt text](img/rfbertugues.png)

### 4.5 LinearSVC + TF-IDF

&emsp;&emsp;Nesta baseline lexical, foi utilizado o TF-IDF (n-gramas) seguido de LinearSVC para classificação das 11 intenções. No teste, o modelo alcançou accuracy = 0,8095, F1-macro = 0,8296 e F1-weighted = 0,8074 (n = 882). Os melhores resultados ocorreram em pedido_midia (F1 = 0,9655; support = 15), pedido_parceria (0,9310), pedido_sugestao (0,9219), duvida_troca (0,8889), cumprimento (0,8718) e reclamacao (0,8548), além de desempenho sólido em encerramento (0,8230) e intencao_irrelevante (0,8105). As maiores perdas concentram-se em intencao_compra (F1 = 0,5753) e elogio (0,7229), com a matriz de confusão apontando transferências relevantes entre duvida_compra e intencao_compra e dispersão de elogio para encerramento e intencao_irrelevante.

![svc](img/svc.png)

&emsp;&emsp;Além dos experimentos comparativos de classificação de intenções apresentados nas Seções 4.1 a 4.5. Também foram desenvolvidas outras frentes de trabalho complementares ao sistema proposto. Essas frentes abrangem três eixos principais. O fine-tuning de modelos de linguagem para adaptação ao domínio de moda e ao tom de voz da marca parceira. A implementação de um sistema de respostas contextuais capaz de considerar simultaneamente o perfil da cliente e o catálogo disponível. E uma análise semântica avançada, baseada em clusterização de mensagens, com o objetivo de identificar padrões recorrentes de comunicação e apoiar a modelagem de intenções. As subseções a seguir descrevem os resultados alcançados em cada uma dessas etapas.

### 4.6 Fine-tuning de Modelos de Linguagem

&emsp;&emsp;Para adaptar o sistema ao domínio específico de moda e ao tom de voz da marca parceira, foi realizado o fine-tuning do modelo Mistral-7B-Instruct v0.3. O processo utilizou a técnica QLoRA (Quantized Low-Rank Adaptation), que combina quantização em 4 bits e inserção de matrizes de baixo-rank em módulos da rede, permitindo treinar apenas uma fração dos parâmetros. Essa abordagem viabilizou o treinamento em GPU de menor capacidade (Google Colab T4), reduzindo significativamente o custo computacional sem comprometer a qualidade do modelo ajustado.

&emsp;&emsp;OO dataset empregado foi composto por transcrições de vídeos de dicas de moda em português, processadas em chunks de até 520 tokens e organizadas no formato instrução–resposta. Após uma época de treinamento supervisionado, o modelo apresentou perplexidade estável e capacidade de gerar respostas curtas, coerentes e contextuais, alinhadas ao estilo consultivo desejado. Como exemplo, ao ser solicitado a sugerir roupas para uma viagem de avião, o modelo respondeu com recomendações simples e práticas, demonstrando sua adaptação ao domínio. 

### 4.7 Sistema de Respostas Contextuais

&emsp;&emsp;Com o objetivo de tornar as interações mais consultivas e personalizadas, foi desenvolvido um sistema de respostas contextuais baseado em recuperação de informações (Retrieval-Augmented Generation – RAG) e formatação especializada. O sistema combina três elementos principais: o perfil da cliente, o catálogo de produtos disponível e um módulo de geração de linguagem adaptado ao estilo da marca. Para isso, utiliza índices BM25 sobre documentos de produto, FAQs e regras de estilo/tamanho, além de formatadores específicos que tratam intenções distintas como recomendação de tamanhos, composição de looks, listagem de itens e respostas a dúvidas gerais.

&emsp;&emsp;Na prática, o sistema é capaz de recuperar fatos do catálogo e ajustar a resposta ao perfil informado (ex.: medidas ou estilo preferido), garantindo recomendações factuais e ao mesmo tempo humanizadas. Em testes, consultas como “Quais tamanhos da peça MB006005GG se ajustam a um busto de 93 cm?” retornaram a grade disponível acompanhada de uma dica de caimento contextualizada. Da mesma forma, pedidos de combinação geraram sugestões consistentes com as regras de estilo, enquanto listagens em linguagem natural resultaram em filtros corretos sobre o catálogo.

### 4.8 Análise Semântica Avançada

&emsp;&emsp;A análise semântica avançada foi conduzida com o objetivo de identificar padrões recorrentes em mensagens de clientes por meio da clusterização de frases semanticamente semelhantes. Para isso, as sentenças foram representadas como vetores utilizando o modelo Sentence-BERT paraphrase-multilingual-MiniLM-L12-v2, reduzidas em dimensionalidade via UMAP e agrupadas com o algoritmo HDBSCAN, resultando em 29 clusters distintos. A rotulagem automática empregou c-TF-IDF, permitindo extrair termos representativos de cada grupo e sugerir rótulos interpretáveis, como reclamacao_tamanho_nao_gostei ou elogio_entrega.

&emsp;&emsp;Os resultados demonstraram a capacidade do método em estruturar grandes volumes de dados textuais em categorias de intenção aplicáveis. Exemplos relevantes incluem clusters de reclamações sobre tamanho e qualidade do produto, dúvidas de compra e troca, sugestões de estilo e elogios à entrega. A visualização bidimensional dos agrupamentos evidenciou a separação semântica entre categorias, ao passo que a saída tabular detalhou a intenção predominante e termos-chave em cada cluster.

### 4.9 Exemplos de Interações com o Sistema

Para ilustrar o comportamento do sistema, foram realizados alguns testes:

1. **Teste de geração de respostas**: avalia a capacidade do modelo de linguagem de gerar recomendações de moda contextualizadas. A Tabela 3 mostra os *prompts* de utilizados e as respostas obtidas.
2. **Teste de classificação de intenções**: analisa a performance do classificador de intenções. A Tabela 4 mostra as entradas analisadas e os valores previstos e reais das intenções.
3. **Teste do sistema RAG**: demonstra a habilidade do sistema de respostas contextuais de fornecer informações do catálogo. A Tabela 5 mostra as consultas realizadas e as respostas obtidas pelo RAG.


<div align="center">
<strong>Tabela 3</strong> – Teste de Geração de Respostas

| Prompt | Resposta |
|---|---|
| Me recomende roupas para um casamento | Sim, eu posso te ajudar a escolher roupas para um casamento. Aqui estão algumas dicas: 1. Verifique o tema do casamento: O tema do casamento pode influenciar a escolha de sua roupa. Por exemplo, se o tema for formal, você pode optar por um vestido longo e elegante. Se o tema for mais informal... |
| Me recomende roupas para uma apresentação no trabalho | Sim, eu posso te ajudar com isso. Aqui estão algumas dicas de moda para uma apresentação no trabalho: 1. Vestido: Um vestido é uma opção clássica e elegante para uma apresentação no trabalho. Se você quiser usar um vestido, escolha um modelo adequado para o seu corpo e de cor neutra, como preto, cinza ou branco. 2. Blazer: Um blazer pode complementar o look... |
| Sugira um look para uma entrevista de emprego | A primeira impressão é fundamental, então, para uma entrevista de emprego, é importante que você se apresente com um look profissional e elegante. Para mulheres, uma blusa ou camisa de tecido sólido, combinada com calça ou saia de tecido sólido ou com padrão discreto, é uma opção adequada. Para homens, uma camisa de tecido sólido é recomendada... |

*Fonte:* Elaboração própria

 </div>

<div align="center">
<strong>Tabela 4</strong> -Teste de Classificação de Intenções

| Entrada | Intencao_correta | Intencao_prevista |
| :--- | :--- | :--- |
| Olá, bom dia! Como vai você? | cumprimento | duvida_compra |
| Obrigado, até mais! | encerramento | encerramento |
| Esse produto está disponível em tamanho M? | duvida_compra | duvida_compra |
| Você poderia me sugerir um bom presente para a... | pedido_sugestao | pedido_sugestao |
| Gostaríamos de propor uma parceria entre nossa... | pedido_parceria | pedido_parceria |
| Recebi meu pedido com defeito e quero uma solu... | reclamacao | duvida_troca |
| Qual foi o resultado do último jogo do corinth... | intencao_irrelevante | duvida_compra |
| Quero comprar a blusa molona. | intencao_compra | intencao_compra |
| Adorei o atendimento, muito eficiente! | elogio | elogio |
| Como faço para trocar um produto que comprei? | duvida_troca | duvida_troca |
| Você pode me enviar fotos do produto em alta r... | pedido_midia | pedido_midia |

*Fonte:* Elaboração própria

 </div>

<div align="center">
<strong>Tabela 5</strong> – Teste do Sistema RAG

| Consulta | Resposta RAG |
|---|---|
| Quais cores estão disponíveis para a blusa molona? | Produto: BLUSA MOLONA (AM02607) da Angela Motta<br>Tamanhos disponíveis: P, M, G<br>Preço: R$ 299,00<br>Tags: blusa, molona, malha, casual<br>Descrição: Blusa molona com modelagem muito simples, feita de malha que se adapta bem a qualquer tipo físico. Recomenda-se tamanho M para caimento amplo sem ficar justa.<br>Disponibilidade: 4 unidades em estoque<br><br>_Fonte_: catalog_real/product, politicas_oficiais/faq<br><br>Contexto adicional: cores podem aparecer diferentes no catálogo virtual. |
| Qual o preço da blusa molona? | nan<br><br>_Fonte_: faq_xlsx/faq |
| A saia tech tem qual tamanho disponível? | Para confirmar a grade de tamanhos, me diga o SKU ou o nome completo da peça.<br><br>_Fonte_: faq_xlsx/faq |
| Como lavar a saia tech corretamente? | Produto: Saia Tech (SKT-TECH) da Curadobia<br>Tamanhos disponíveis: P,M,G<br>Preço: R$ 470,00<br>Descrição: Peça com estilo utilitário, indicada para combinar com alfaiataria leve e acessórios de impacto.<br>_Fonte_: catalog/product, faq_xlsx/faq |
*Fonte:* Elaboração própria

 </div>

&emsp;&emsp; A partir dos testes qualitativos, simulando situações de uso mo chatbot, nota-se que o modelo identifica corretamente as intenções, exceto intenção irrelevante, cumprimento e reclamação, que possuem um impacto menor ao serem classificadas erroneamente. Nos demais testes, o modelo apresentou um resultado satisfatório.

## 5. Análise e Discussão

&emsp;&emsp;A comparação entre os modelos deixa evidente que o procedimento de integração de **BERTugues com CNN** (encoder congelado) apresentou o melhor equilíbrio entre desempenho e custo computacional dentre as diferentes técnicas aplicadas, alcançando *accuracy* de 0,85 e *macro-F1* de 0,79. Esse resultado superou ligeiramente os obtidos pelo **BERTimbau** e pelo **BERTugues fine-tuned**, ambos com uma acurácia em torno de 0,83–0,84, e de forma expressiva o **LinearSVC com TF-IDF** (0,81 de *accuracy*) e a abordagem híbrida **Random Forest + BERTugues** (0,76 de *accuracy*).

&emsp;&emsp;Partindo de um ponto de vista prático, observa-se que os modelos baseados em *Transformers* foram mais eficazes em capturar nuances semânticas, especialmente em classes formulaicas (e.g., *cumprimento*, *encerramento*). De modo adverso, no entanto, os modelos robustos como BERTimbau e BERTugues apresentaram limitações em intenções semânticas contextualmente próximas, como *dúvida_compra* e *intenção_compra*, problema já reportado por Hussain e Nuruzzaman (2018), que apontam dificuldades de generalização em diálogos com sobreposição de intenções.

&emsp;&emsp;Tomando como comparação trabalhos similares, os resultados são consistentes com os achados de **Chaurasia et al. (2023)**, que destacam a vantagem de arquiteturas híbridas que utilizam uma combinação entre *embeddings contextuais* e camadas adicionais de classificação com a proposta de lidar com ruído e variação lexical em interações de clientes. O desempenho superior do CNN + BERTugues corrobora esse ponto, mostrando que a captura de padrões locais (via redes convolucionais, neste caso) complementa a semântica contextual fornecida pelo Transformer.

&emsp;&emsp;Ademais, os valores obtidos situam-se acima dos *baselines* reportados na literatura acadêmica nacional, como, por exemplo, o estudo de **Saito (2020)**, que destaca a importância de personalização e segmentação de intenções, mas não apresenta métricas comparáveis acima de 0,80 de *accuracy*. Em contrapartida, o modelo desenvolvido alcançou métricas robustas e significativamente consistentes, mesmo em categorias de menor suporte, como *pedido_parceria* (F1 = 0,98), ainda que tenha falhado em *pedido_midia*, categoria essa com baixíssima representatividade nos dados totais.

&emsp;&emsp;De forma geral, os resultados sugerem que a combinação de *embeddings contextuais* multidomínio (BERTugues) com camadas convolucionais é vantajosa em cenários de atendimento digital em moda de alto padrão, nos quais a linguagem dos clientes mistura formalidade e coloquialismos. Essa constatação abre espaço para trabalhos futuros voltados a estratégias de *data augmentation* para classes minoritárias, bem como investigações sobre *prompt-based learning* com modelos generativos mais recentes, possibilitando a exploração de metodologias e técnicas que podem incrementar a experiência conversacional dos usuários e reconhecer plenamente suas expectativas.

&emsp;&emsp;Complementarmente, a Sprint 3 trouxe contribuições relevantes em três eixos distintos. O fine-tuning do Mistral-7B-Instruct com QLoRA demonstrou que é possível adaptar um LLM ao domínio da moda e ao tom de voz da marca parceira de forma eficiente em termos computacionais, gerando respostas consultivas, curtas e coerentes. O sistema de respostas contextuais com RAG apresentou desempenho satisfatório, sendo capaz de recomendar produtos e responder a consultas factuais ao combinar informações do catálogo com o perfil da cliente. Apesar de avanços, observou-se que a recuperação de contexto ainda carece de melhorias, uma vez que algumas respostas retornaram incompletas ou parcialmente corretas. Por fim, a análise semântica via clusterização revelou padrões recorrentes de comunicação, estruturando mensagens em grupos interpretáveis como reclamações, dúvidas e elogios, o que pode apoiar tanto a evolução do classificador supervisionado quanto a compreensão do comportamento das clientes.

&emsp;&emsp;Esses resultados qualitativos reforçam que a integração de modelos supervisionados, técnicas de fine-tuning leve e mecanismos de recuperação amplia o potencial do sistema, aproximando-o de um chatbot consultivo e personalizado. A partir dos testes, nota-se a necessidade de aprimorar o sistema de classificação.


## Conclusão 

&emsp;&emsp; O presente trabalho teve como objetivo desenvolver um sistema de classificação de intenções e respostas contextuais, além de um *chatbot* voltado para o atendimento de clientes da empresa parceira, integrando modelos baseados em Transformers e técnicas de aprendizado supervisionado. A partir dos experimentos conduzidos, verificou-se que a arquitetura CNN + BERTugues, com o encoder congelado, apresentou o melhor equilíbrio entre desempenho e custo computacional, alcançando accuracy = 0,85, superando o BERTimbau (accuracy = 0,84) e o BERTugues fine-tuned (accuracy = 0,83). Esse desempenho confirma a eficácia da combinação entre embeddings contextuais e filtros convolucionais para capturar simultaneamente nuances semânticas e padrões lexicais locais em interações curtas e informais.

&emsp;&emsp; Os resultados também demonstraram a relevância de diferentes abordagens. O fine-tuning do modelo Mistral-7B-Instruct com QLoRA mostrou que é possível adaptar grandes modelos de linguagem ao tom de voz da marca parceira de forma eficiente, enquanto o sistema de respostas contextuais (RAG) evidenciou potencial para oferecer recomendações personalizadas e coerentes. Já a análise semântica via clusterização contribuiu para identificar padrões recorrentes de comunicação, auxiliando na compreensão do comportamento das clientes e na evolução do classificador.

 &emsp;&emsp; Em síntese, os objetivos propostos foram alcançados, demonstrando que a combinação de Transformers, CNN e estratégias de adaptação leve constitui uma solução promissora para sistemas conversacionais em domínios especializados. Para futuros trabalhos e outras aplicações, recomenda-se explorar técnicas de data augmentation para ampliar o desempenho em classes minoritárias, investigar métodos de prompt-based learning com LLMs recentes e aprimorar os mecanismos de recuperação de contexto no módulo RAG, de modo a tornar o chatbot ainda mais preciso e sensível às intenções do usuário. 

## 6. Referências

CHAURASIA, Shubham; JAIN, Shubha; VISHWKARMA, Hari Om; SINGH, Nishant. Conversational AI unleashed: A comprehensive review of NLP-powered chatbot platforms. IRE Journals, v. 7, n. 3, p. 1-8, set. 2023. Acesso em: 17/08/2025.

EXAME; APENAS 20% dos clientes têm boa experiência com chatbot. Entenda o que pode estar faltando na sua IA. *In:* EXAME – Bússola, 12 nov. 2024, 13h00. Disponível em: https://exame.com/bussola/apenas-20-dos-clientes-tem-boa-experiencia-com-chatbot-entenda-o-que-pode-estar-faltando-na-sua-ia/. Acesso em: 17 ago. 2025.

NURUZZAMAN, Mohammad; HUSSAIN, Omar Khadeer. A Survey on Chatbot Implementation in Customer Service Industry through Deep Neural Networks. School of Business University of New South Wales, Australia, 2018. Acesso em: 14/08/2025.

DEVLIN, J. et al. BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding. *Proceedings of NAACL-HLT 2019*, 2019. Disponível em: <https://arxiv.org/abs/1810.04805>.

SALTON, G.; BUCKLEY, C. Term-weighting approaches in automatic text retrieval. *Information Processing & Management*, v. 24, n. 5, p. 513-523, 1988.  

VASWANI, A. et al. Attention Is All You Need. *Advances in Neural Information Processing Systems (NeurIPS)*, 2017.  

SOUZA, F.; NOGUEIRA, R.; LOTUFO, R. BERTimbau: Pretrained BERT Models for Brazilian Portuguese. *Proceedings of the Brazilian Conference on Intelligent Systems (BRACIS)*, 2020.  


ZAGO, R. M.; PEDOTTI, L. A. S. BERTugues: A Novel BERT Transformer Model Pre-trained for Brazilian Portuguese. *Semina: Ciências Exatas e Tecnológicas*, 2024.  

AMIN, M. Z.; NADEEM, N. Convolutional Neural Network: Text Classification Model for Open Domain Question Answering System. arXiv:1809.02479, 2018. 

SAITO, M. F.; MIURA, V. T. **Processamento Natural de Linguagem: Sistema de Recomendações e Explicações**. 2020. Trabalho de Conclusão de Curso (Graduação em SEngenharia Mecatrônica) – Escola Politécnica, Universidade de São Paulo, São Paulo, 2020. Acesso em: 17 ago. 2025.

