"""
Este código é utilizado para consolidar todos os arquivos txt e csv que podem ser uilizados pelo RAG em um único arquivo markdown, facilitando o processo de retrieval das informações.
"""

import csv
from pathlib import Path

# ---------- Configuração ----------
# Raízes das pastas
DIR_TXT = Path("txt")
DIR_CSV = Path("csv")

# Saída
ARQUIVO_SAIDA = Path("consolidado.md")

# Ordem e títulos desejados para TXT e CSV (usa nomes exatos, com acentos)
TXT_ORDEM = [
    ("termos_de_uso.txt",         "Termos de Uso"),
    ("politica_de_pagamento.txt", "Política de Pagamento"),
    ("politica_envio.txt",     "Política de Envio"),
    ("politica_privacidade.txt",    "Termos de Privacidade"),
]

CSV_ORDEM = [
    ("estoque.csv",             "Estoque"),
    ("vocabulario.csv",         "Vocabulário"),
    ("perguntas_frequentes.csv", "Perguntas Frequentes"),
]
# ----------------------------------


def ler_txt(caminho: Path) -> str:
    # Lê como UTF-8 (aceita BOM) e substitui caracteres inválidos se houver
    with caminho.open("r", encoding="utf-8-sig", errors="replace") as f:
        return f.read().rstrip()


def escapar_md_pipe(s: str) -> str:
    # Escapa '|' para não quebrar a tabela Markdown
    return s.replace("|", r"\|")


def csv_para_tabela_md(caminho: Path) -> str:
    # Converte um CSV em uma tabela Markdown
    # Detecta separador simples: vírgula por padrão
    with caminho.open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        # Se precisar suportar ; como separador, troque para delimiter=";"
        leitor = csv.reader(f, delimiter=",")
        linhas = list(leitor)

    if not linhas:
        return "_(arquivo CSV vazio)_"

    # Cabeçalho
    header = [escapar_md_pipe(h.strip()) for h in linhas[0]]
    # Linhas
    body = [[escapar_md_pipe(c.strip()) for c in row] for row in linhas[1:]]

    # Monta tabela Markdown
    out = []
    out.append("| " + " | ".join(header) + " |")
    out.append("| " + " | ".join("---" for _ in header) + " |")
    for row in body:
        # Garante o mesmo número de colunas
        if len(row) < len(header):
            row = row + [""] * (len(header) - len(row))
        elif len(row) > len(header):
            row = row[:len(header)]
        out.append("| " + " | ".join(row) + " |")
    return "\n".join(out)


def main():
    partes_md = []

    # 1) TXT primeiro, na ordem definida
    for nome_arquivo, titulo in TXT_ORDEM:
        caminho = DIR_TXT / nome_arquivo
        if not caminho.exists():
            partes_md.append(
                f"# {titulo}\n_(arquivo não encontrado: {caminho})_")
            continue
        conteudo = ler_txt(caminho)
        partes_md.append(f"# {titulo}\n{conteudo}")

    # 2) CSV em seguida, na ordem definida
    for nome_arquivo, titulo in CSV_ORDEM:
        caminho = DIR_CSV / nome_arquivo
        if not caminho.exists():
            partes_md.append(
                f"# {titulo}\n_(arquivo não encontrado: {caminho})_")
            continue
        tabela_md = csv_para_tabela_md(caminho)
        partes_md.append(f"# {titulo}\n{tabela_md}")

    # Salvar arquivo final
    ARQUIVO_SAIDA.write_text("\n\n\n".join(partes_md) + "\n", encoding="utf-8")
    print(f"Markdown gerado em: {ARQUIVO_SAIDA.resolve()}")


if __name__ == "__main__":
    main()
