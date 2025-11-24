from typing import Generator
import sqlite3
import os

DB_PATH = os.getenv("DB_PATH", "database.db")

def get_db() -> Generator[sqlite3.Connection, None, None]:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        yield conn
    finally:
        conn.close()

def init_db() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()

        cur.execute("""
        CREATE TABLE IF NOT EXISTS Cliente (
            cliente_id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            canal TEXT,
            telefone TEXT,
            user_ig TEXT
        )
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS Vocabulario (
            vocabulario_id INTEGER PRIMARY KEY AUTOINCREMENT,
            termo TEXT NOT NULL
        )
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS Perguntas_frequentes (
            perguntas_frequentes_id INTEGER PRIMARY KEY AUTOINCREMENT,
            numero INTEGER,
            categoria_segmentacao TEXT,
            pergunta TEXT,
            resposta TEXT
        )
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS Pedidos (
            pedido_id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id INTEGER,
            data_pedido TEXT DEFAULT CURRENT_TIMESTAMP,
            status TEXT,
            valor_total REAL,
            FOREIGN KEY (cliente_id) REFERENCES Cliente(cliente_id)
        )
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS Produtos (
            produto_id INTEGER PRIMARY KEY AUTOINCREMENT,
            SKU TEXT UNIQUE NOT NULL,
            categoria TEXT,
            material TEXT,
            tamanhos_disponiveis TEXT,
            preco REAL,
            quantidade_disponivel INTEGER
        )
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS Itens_pedido (
            item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            pedido_id INTEGER,
            produto_id INTEGER,
            quantidade INTEGER,
            preco_unitario REAL,
            FOREIGN KEY (pedido_id) REFERENCES Pedidos(pedido_id),
            FOREIGN KEY (produto_id) REFERENCES Produtos(produto_id)
        )
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS Parceiros (
            parceiro_id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            endereco TEXT,
            politica_devolucao TEXT,
            prazo_entrega TEXT
        )
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS Intencoes (
            intencao_id INTEGER PRIMARY KEY AUTOINCREMENT,
            mensagem TEXT,
            cliente_id INTEGER,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            intencao TEXT,
            status_processamento TEXT DEFAULT 'pendente',
            pedido_id INTEGER,
            produto_id INTEGER,
            FOREIGN KEY (cliente_id) REFERENCES Cliente(cliente_id),
            FOREIGN KEY (pedido_id) REFERENCES Pedidos(pedido_id),
            FOREIGN KEY (produto_id) REFERENCES Produtos(produto_id)
        )
        """)
        conn.commit()