<table>
<tr>

<td>
<a href= "https://www.curadobia.com.br/"><img src="./assets/curadobia.png" alt="Curadobia" border="0" width="70%"></a>
</td>
<td><a href= "https://www.inteli.edu.br/"><img src="./assets/inteli.png" alt="Inteli - Instituto de Tecnologia e Liderança" border="0" width="30%"></a>
</td>
</tr>
</table>

# 🤖 Projeto: Chatbot para recomendação de produtos e responder clientes através de um sistema de processamento de linguagem natural

# 👥 Grupo: G1 - CR.IA

| <a href= "https://www.linkedin.com/in/drielly-farias/"><img src="assets/drielly.png" alt="Drielly Farias"></a> | <a href= "https://www.linkedin.com/in/enzo-bressane-72a030219/"><img src="assets/enzo.png" alt="Enzo Bressane"></a> | <a href= "https://www.linkedin.com/in/ever-felliphe-sousa-da-costa-16001617a/"><img src="assets/ever.png" alt="Ever Feliphe"></a> | <a href= "https://www.linkedin.com/in/gabriel-pelinsari/"><img src="assets/pelinsari.png" alt="Fernando Machado"></a>                              |
| ------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| Drielly Farias                                                                                                                                  | Enzo Bressane                                                                                                               | Ever Feliphe                                                                                                                      | Gabriel Pelinsari                                                                                                                              |
| <a href= "https://www.linkedin.com/in/fernando-machado-santos/"><img src="assets/fernando.png" alt="Fernando Machado"></a>               | <a href= "https://www.linkedin.com/in/heloisa-cavalcanti-oliveira/"><img src="assets/heloisa.jpg" alt="Heloísa Oliveira"></a>    | <a href= "https://www.linkedin.com/in/jo%C3%A3o-paulo-da-silva-a45229215/"><img src="assets/joao.png" alt="João Paulo"></a>               | <a href= "https://www.linkedin.com/in/mauricio-azevedo-neto/"><img src="assets/mauri.jpg" alt="Maurício Azevedo"></a> |
| Fernando Machado                                                                                                                                    | Heloísa Oliveira                                                                                                         | João Paulo                                                                                                                         | Maurício Azevedo                                                                                                                           |

# 📖 Descrição

O Curadobia enfrenta o desafio de escalar um atendimento realmente personalizado, humano e consultivo, que é o seu maior diferencial, sem cair em respostas genéricas ou robóticas. Como marketplace com forte curadoria, as clientes da empresa buscam dicas práticas, combinações de peças, informações de modelagem e caimento, e orientação alinhada ao seu estilo de vida. Para isso, este grupo desenvolveu a **B.IA**, um chatbot inteligente com PLN e recomendações personalizadas, capaz de responder dúvidas, sugerir produtos e guiar a compra.

# 📂 Estrutura de pastas

```
📁 2025-2A-T07-CC11-G01/
├── 📂 apps/          # Implementação completa da aplicação (frontend e backend)
├── 📂 assets/        # Recursos visuais utilizados na documentação
├── 📂 docs/          # Artigo científico e documentação dos experimentos realizados em cada sprint
├── 📂 notebooks/     # Análises exploratórias e desenvolvimento iterativo dos modelos de ML
└── 📂 slides/        # Apresentações das sprint reviews
```

# ⚙️ Requisitos

## Requisitos para execução dos notebooks

Para executar os notebooks deste projeto, é **necessário um ambiente com GPU**, pois os modelos desenvolvidos realizam processamento intensivo de dados, análise de grandes volumes de informações e inferências em tempo real.

**Recomendação:** Utilize o [Google Colab](https://colab.research.google.com/) com a assinatura **Colab Pro** para ter acesso à GPU **NVIDIA A100**. Esta GPU oferece:
- Alto desempenho para treinamento de modelos de deep learning
- Memória VRAM suficiente para processar batches grandes de dados
- Aceleração significativa no tempo de execução (até 100x mais rápido que CPU)

Notebooks executados sem GPU podem levar horas ou até dias para completar, além de poderem enfrentar limitações de memória ao processar os datasets.

## Requisitos de Software e Hardware

### Hardware
- **Processador:** Dual-core 2.0 GHz ou superior
- **Memória RAM:** Mínimo 8GB (recomendamos superior a 16GB)
- **Conexão de internet:** Necessária para instalação de dependências

### Software
- **Python:** Versão 3.8 ou superior
- **Navegador web:** Chrome, Firefox, Edge ou Safari (versões atualizadas)
- **Sistema Operacional:** Windows 10/11, macOS 10.14+, ou Linux (Ubuntu 20.04+)

# 🚀 Instruções para execução

### Vídeo demonstração

[Assista a demonstração no YouTube](https://youtu.be/2iKyq8cPQKA)


## 1. Clone o repositório

```bash
git clone https://github.com/Inteli-College/2025-2A-T07-CC11-G01.git
cd 2025-2A-T07-CC11-G01
```

## 2. Execute os componentes da aplicação

Para entender e executar as diferentes partes deste projeto, siga o passo a passo dos arquivos `README.md` presentes em cada subdiretório da pasta `apps`:

```
📁 apps/
├── 📂 back-chatbot/
│   └── 📄 README.md          # Instruções para executar o backend
├── 📂 front-chatbot/
│   └── 📄 pagina.html        # Interface do chatbot (abrir diretamente no navegador)
└── 📂 fluxos_intencao/
    └── 📂 implementcao_fluxo/
        └── 📄 readme.md      # Instruções para executar os fluxos de intenção - apoio ao backend
```

Consulte cada `README.md` específico para instruções da instalação e execução de cada componente.

# 📄 Licença

<p xmlns:cc="http://creativecommons.org/ns#" xmlns:dct="http://purl.org/dc/terms/"><a property="dct:title" rel="cc:attributionURL" href="https://github.com/Inteli-College/2025-2A-T07-CC11-G01">B.IA</a> by <a rel="cc:attributionURL dct:creator" property="cc:attributionName" href="https://www.inteli.edu.br/">Inteli, Drielly Santana Farias, Enzo Schiezaro Bressane, Ever Felliphe Sousa da Costa, Fernando Machado dos Santos, Gabriel Pelinsari Ribeiro, Heloisa Cavalcanti Oliveira, João Paulo da Silva, Maurício de Azevedo Neto</a> is licensed under <a href="https://creativecommons.org/licenses/by/4.0/?ref=chooser-v1" target="_blank" rel="license noopener noreferrer" style="display:inline-block;">CC BY 4.0<img style="height:22px!important;margin-left:3px;vertical-align:text-bottom;" src="https://mirrors.creativecommons.org/presskit/icons/cc.svg?ref=chooser-v1" alt=""><img style="height:22px!important;margin-left:3px;vertical-align:text-bottom;" src="https://mirrors.creativecommons.org/presskit/icons/by.svg?ref=chooser-v1" alt=""></a></p>