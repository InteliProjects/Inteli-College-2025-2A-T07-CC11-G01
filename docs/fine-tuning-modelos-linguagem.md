# Fine-tuning Modelos de Linguagem

&emsp;&emsp; O *fine-tuning* é o processo de adaptar um modelo de linguagem previamente treiando a um domínio ou tarefa específica, ajustando seus parâmetros de forma direcionada. Esse procedimento permite aproveitar o conhecimento geral já adquirido pelo modelo em grandes volumes de dados e especialiá-lo para necessidades particulares. Nesse contexto, o avanço dos Modelos de Linguagem de Grande Escala (LLMs) tem possibilitado aplicações em diversos domínios, mas o custo de treinamento completo desses modelos inviabiliza seu uso em contextos específicos. Para contornar isso, técnicas de *fine-tuning* como o QLoRA, permitem ajustar os modelos pré-treinados utilizando menos memória de GPU e reduzindo o tempo de treinamento.

&emsp;&emsp; No notebook [Fine-tuning QLoRA.ipynb](../notebooks/Sprint%203/Fine-tuning%20QLoRA.ipynb), é realizado um *fine-tuning* supervisionado (SFT - Supervised Fine-Tuning) no modelo Mistral-7B-Instruct v0.3, com o objetivo de adaptá-lo à geração de dicas de moda em língua portuguesa, a partir de transcrições disponibilizadas em arquivos *.txt*.

## Metdologia

### Dataset

&emsp;&emsp; O conjunto de dados utilizados consiste em transcrições textuais extraídas de arquivos *.txt*. Esses arquivos foram obtidos por meio do notebook [TranscricoesBia.ipynb](../notebooks/Sprint%203/TranscricoesBia.ipynb), em que é feito uma seleção de vídeos do Youtube de dicas de moda da empresa parceira para terem seus áudios baixados e transcirtos. Cada documento foi então processado em chunks de até 520 tokens, garantindo melhor aproveitamento de VRAM disponível. Assim, as amosytras foram estruturadas em formato: **Instrução -> Resposta**, típico em *fine-tuning* de LLMs, conforme *Exemplo 1.*

<div align="center">
  <strong>Exemplo 1</strong> – Instrução -> Resposta
  <br>
  <h3>Instrução</h3>
  Dê dicas de moda claras e práticas sobre {tema escolhido}

  <h3>Resposta</h3>
  {conteúdo do chunk}
</div>


### Modelo Base

&emsp;&emsp; O modelo utilizado foi o *Mistral-7B-Instruct v0.3*, reconhecido pela boa capacidade de alinhamento em múltiplos idiomas. O fine-tuning foi feito em GPU T4 disponível no Google Colab.

#### Técnica de Fine-tuning

&emsp;&emsp;O treinamento foi realizado com QLoRA (Quantized Low-Rank Adaptation), que combina:
- Quantização em 4 bits (NF4): reduzindo o custo computacional.
- LoRA: inserção de matrizes de baixo-rank em módulos específicos da rede (q_proj, k_proj, v_proj, etc.).

&emsp;Essa técnica permite treinar apenas uma fração dos parâmetros, reduzindo custo de GPU e espaço de armazenamento.

## Treinamento e experimentos

### Preparação do Ambiente

- Instalação de versões estáveis de transformers, datasets, accelerate, peft e bitsandbytes.
- Desativação do Weights & Biases para evitar logs externos.
- Login no Hugging Face Hub para acesso ao modelo base.

### Treinamento 

&emsp;&emsp;Parâmetros principais:
- Batch size efetivo: 16 (via gradient accumulation).
-Learning rate: 2e-4.
-Scheduler: cosine.
-Epochs: 1 (teste inicial de sanidade).
-Block size: 1024 tokens.

&emsp;&emsp;O dataset foi dividido em 90% treino e 10% validação.

### Avaliação

&emsp;&emsp; A métrica de avaliação utilizada foi a perplexidade, calculada sobre o conjunto de validação.

## Resultados

&emsp;&emsp;De acordo com os resultados obtidos, o modelo conseguiu ser treinado com o GPU T4 com batch size 1 e QLoRA ativo, além de ter se ajustado corretamente às transcrições fornecidas. Assim, na inferência, ele foi capaz de gerar dicas de moda coerentes, curtas e contextuais em português conforme o *Exemplo 2*, mostrando que a aplicação do QLoRA foi eficaz para o *fine-tuning* de LLMs e que o uso de *chunks* de texto possibilitou melhor aproveitamento das transcrições.

<div align="center">
  <strong>Exemplo 2</strong> – Instrução -> Resposta
  <br>
  <h3>Instrução</h3>
  "Me dê uma dica de roupas para utilizar no avião."

  <h3>Resposta</h3>
  "Opte por roupas leves e confortáveis, como calça de tecido elástico e camiseta básica, combinadas com um casaco leve para o ar-condicionado."
</div>

## Conclusão

&emsp;&emsp;Este trabalho demonstrou a viabilidade do fine-tuning de modelos de linguagem de grande porte utilizando QLoRA em um domínio específico (consultoria de moda). O processo mostrou-se eficiente em termos de uso de GPU e qualidade de geração textual. Entretanto, melhorias podem ser feitas em futuros trabalhos como:
- Treinar com datasets mais amplos e variados.
- Avaliar o modelo em métricas adicionais de coerência e relevância.
- Explorar técnicas complementares como RAG (Retrieval-Augmented Generation) para enriquecer as respostas com dados externos.