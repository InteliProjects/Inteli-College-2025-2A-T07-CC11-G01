### 2.9 Fine-tuning do Modelo de Linguagem  

&emsp;&emsp;Após o pré-processamento e mapeamento de intenções, foi realizada a etapa de ajuste fino (*fine-tuning*) de um modelo de linguagem, com o objetivo de especializá-lo na linguagem e estilo usado pela Curadoria durante os atendimentos *online*.

&emsp;&emsp;O modelo base escolhido foi o **Mistral-7B-Instruct-v0.2**, disponibilizado pelo Hugging Face, um LLM de 7 bilhões de parâmetros otimizado para instruções e diálogos. Para viabilizar o treinamento em ambiente com recursos computacionais limitados (Google Colab A100), foi usada a técnica de Low-Rank Adaptation (LoRA), que permite adaptar o modelo sem necessidade de atualizar todos os parâmetros originais.  

&emsp;&emsp;O dataset utilizado nessa etapa foi estruturado em formato **JSONL**, contendo pares de *prompt* (mensagem do cliente) e *completion* (resposta esperada do assistente). A tokenização foi realizada com o `AutoTokenizer` do modelo, definindo comprimento máximo de 256 tokens.  

&emsp;&emsp;O modelo foi carregado em FP16 (16-bit floating point), formato que reduz o consumo de memória e acelera o treinamento sem comprometer de forma significativa a performance. Em seguida, o LoRA foi configurado com os seguintes hiperparâmetros:  

- **Rank (r):** 8  
- **Fator de escalonamento (α):** 16
- **Dropout:** 0,05  
- **Camadas-alvo:** projeções de consultas e valores (*q_proj* e *v_proj*)  

&emsp;&emsp;O treinamento supervisionado foi conduzido por 3 épocas, com *batch size* efetivo de 16 (via *gradient accumulation*), taxa de aprendizado de \(2 \times 10^{-4}\), e precisão mista (*mixed precision training*). Durante o processo, foram salvos *checkpoints* periódicos no Google Drive.  

&emsp;&emsp;Finalizado o treinamento, o modelo foi publicado no Hugging Face Hub, através do endereço https://huggingface.co/Dri262626/mistral_curadobia, permitindo o uso para público.

&emsp;&emsp;Na tentativa de aprimorar resultados e explorar novas features, foi conduzida uma segunda etapa de experimentação, desta vez utilizando o modelo Flan-T5. Esse modelo, de arquitetura encoder-decoder, foi utilizado como camada de polimento das respostas, reescrevendo textos em português claro e natural, com parâmetros de geração controlada (beam search de 4 feixes, até 80 novos tokens).

&emsp;&emsp;O dataset, proveniente de arquivos CSV/XLSX, foi tokenizado com comprimento máximo de 512 tokens. O treinamento foi conduzido em ambiente local, avaliando métricas básicas como acurácia e F1-score macro, para verificar a consistência na classificação de intenções e na qualidade das respostas.

&emsp;&emsp;Diferentemente do primeiro experimento, esse modelo não foi publicado no Hugging Face Hub, permanecendo apenas em ambiente local para testes e análises internas. Os resultados mostraram melhorias na fluidez e consistência estilística das respostas, servindo como base para ajustes futuros na arquitetura e nos fluxos de atendimento.
