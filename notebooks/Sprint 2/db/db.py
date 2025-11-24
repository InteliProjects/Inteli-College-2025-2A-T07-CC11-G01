import sqlite3

conn = sqlite3.connect("database.db")
cur = conn.cursor()

cur.execute("""
CREATE TABLE Cliente (
    cliente_id INTEGER PRIMARY KEY AUTOINCREMENT,
    canal TEXT,
    telefone TEXT,
    user_ig TEXT
)
""")

cur.execute("""
CREATE TABLE Pedidos (
    pedido_id INTEGER PRIMARY KEY AUTOINCREMENT,
    cliente_id INTEGER,
    data_pedido TEXT DEFAULT CURRENT_TIMESTAMP,
    horario_pedido TEXT,
    status TEXT,
    valor_total REAL,
    CEP_entrega TEXT,
    FOREIGN KEY (cliente_id) REFERENCES Cliente(cliente_id)
)
""")

cur.execute("""
CREATE TABLE Produtos (
    produto_id INTEGER PRIMARY KEY AUTOINCREMENT,
    SKU TEXT UNIQUE NOT NULL,
    marca TEXT,
    variacao TEXT,
    tamanhos_disponiveis TEXT,
    preco REAL,
    quantidade_disponivel INTEGER,
    parceiro_id INTEGER,
    FOREIGN KEY (parceiro_id) REFERENCES Parceiros(parceiro_id)
)
""")

cur.execute("""
CREATE TABLE Itens_pedido (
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
CREATE TABLE Parceiros (
    parceiro_id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    endereco TEXT,
    politica_devolucao TEXT,
    prazo_entrega TEXT
)
""")

cur.execute("""
CREATE TABLE Mensagens (
    mensagem_id INTEGER PRIMARY KEY AUTOINCREMENT,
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
