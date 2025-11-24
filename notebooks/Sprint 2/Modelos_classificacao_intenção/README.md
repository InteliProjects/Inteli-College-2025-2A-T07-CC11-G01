
# Modelos de classificação de intenções

Aqui foram desenvolvidos modelos de classificação de intenções com abordagens distintas para explorar diferentes arquiteturas e representações (embeddings), visando comparar desempenho e arquitetura.

## Estrutura do repositório / como executar

O diretório está organizado em subpastas correspondentes aos modelos e vetorizadores utilizados. O padrão de nome é `Modelo + Vetorização` — por exemplo `CNN + BERTugues` contém o notebook que usa o embedding BERTugues e uma CNN como classificador.

Para executar:

1. Abra o notebook desejado (por exemplo, no Colab).
2. Certifique-se de que os dados e pesos (se for o caso) estão disponíveis localmente ou no Google Drive.
3. Execute as células (no Colab: *Runtime → Run all*).

Se for usar Colab e quiser carregar arquivos do Drive:

```python
from google.colab import drive
drive.mount('/content/drive')
# então ajuste a variável pdfs_path / data_path para o caminho em /content/drive/MyDrive/...
```

### Dependências principais

* Python (3.8+ recomendado)
* torch
* transformers
* scikit-learn
* pandas
* numpy
  (Use um `requirements.txt` no repositório para fixar versões.)

## Modelos pré-treinados disponíveis

* **SequenceClassificationBERTimbau** — disponível no Hugging Face:
  `https://huggingface.co/everfelps/Intention-classifier-Artefato-SPR2`
  Exemplo de carregamento:

  ```python
  from transformers import AutoModelForSequenceClassification, AutoTokenizer

  repo = "everfelps/Intention-classifier-Artefato-SPR2"
  tokenizer = AutoTokenizer.from_pretrained(repo)
  model = AutoModelForSequenceClassification.from_pretrained(repo)
  model.eval()
  ```

* **CNN + BERTugues** — pesos disponíveis no Google Drive (separados em `full` e `state_dict`):
  `https://drive.google.com/drive/folders/1f9NIU--0H4rstOlSORRr1-GjbekSEsLe?usp=sharing`

  Como carregar (exemplos):

  ```python
  # Se os pesos foram salvos como state_dict (recomendado)
  import torch
  from modelo import BertCNNClassifier  # importe a definição da classe do seu código

  model = BertCNNClassifier(...)
  model.load_state_dict(torch.load("caminho/para/state_dict.pt", map_location="cpu"))
  model.eval()

  # Se foi salvo o modelo completo (menos portátil)
  model = torch.load("caminho/para/full_model.pt", map_location="cpu")
  model.eval()
  ```

  Observações:

  * Recomenda-se salvar/compartilhar **state\_dict** e incluir a definição da classe no repositório. Isso evita problemas de compatibilidade de serialização.
  * Use `map_location="cpu"` no carregamento em ambientes sem GPU; em Colab, para GPU, mova o modelo para `device = torch.device("cuda")`.

## Notas sobre tokenizer / checkpoints

Sempre que possível carregue o *tokenizer* a partir do mesmo checkpoint/artefato do modelo para garantir compatibilidade de vocabulário e tokenização. Exemplo:

```python
tokenizer = AutoTokenizer.from_pretrained("nome_do_repo_ou_caminho_local")
```
**OBS:no caso de utilizar o modelo com BERTimbau usar o repo:"neuralmind/bert-base-portuguese-cased". Caso for utilizar a CNN usar o :"ricardoz/BERTugues-base-portuguese-cased"**

## Fonte dos dados

Os dados utilizados são mensagens consolidadas do Instagram e WhatsApp (coletadas e anonimizada conforme política do projeto) combinadas com mensagens sintéticas geradas e pré-processadas. O pré-processamento inclui limpeza, normalização e tokenização adequada ao modelo.

## Separação treino / teste

Como padrão, foi utilizada a proporção **70/30** para treino/teste. 


## Resultados

Aqui estão os resultados dos modelos

| Modelo                             | Accuracy  | Observações                        |
| ---------------------------------- | -------- | ---------------------------------- |
| BERTimbau (SequenceClassification) | 0.84          | fine-tuned por 20 épocas           |
| CNN + BERTugues                    | 0.85          | BERT congelado |
| BERTugues (SequenceClassification)           | 0.83          | fine-tuned por 20 época|
| RF + BERTugues                    | 0.75          | embedding congelado |
| LinearSVC + TF-IDF   | 0.80          | Testou abordagens como retirar emojis/não retirar |

