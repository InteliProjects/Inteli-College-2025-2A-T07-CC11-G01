## Instruções rápidas

Inicialize criando uma .venv, além, é claro, de baixar os requisitos presentes em requirements.txt

`pip install -r requirements.txt`

Para rodar esse projeto, abra o terminal na raiz da pasta com todos os códigos:

`uvicorn app.main:app --reload`

`uvicorn classify:app --host 127.0.0.1 --port 9000 --reload`

`uvicorn text_generator:app --host 127.0.0.1 --port 9001 --reload`

**Obs: É IMPORTANTE ESTAR LOGADO NO HUGGING FACE, NA CLI LOCAL:**

1 - Rode o código a seguir no terminal: `huggingface-cli login`

2 - Adicione a sua chave de acesso do HuggingFace (geralmente começa com hf_XXXXXX)

Obs 2: Com um novo modelo, é só mudar o link do HuggingFace presente no arquivo chamado `classify.py`, indicando o novo modelo de classificação.

Obs 3: Com um novo modelo, é só mudar o link do HuggingFace presente no arquivo chamado `text_generator.py`, indicando o novo modelode geração de texto(LLM).