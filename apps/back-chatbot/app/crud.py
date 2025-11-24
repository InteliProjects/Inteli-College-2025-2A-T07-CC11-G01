from typing import List, Dict, Any, Optional
import sqlite3
from fastapi import HTTPException
from .schemas import (
    ClienteCreate, ClienteOut, PedidoCreate, PedidoOut,
    ProdutoCreate, ProdutoOut, ItemPedidoCreate, ItemPedidoOut,
    ParceiroCreate, ParceiroOut, IntencaoCreate, IntencaoOut,
    PerguntasFrequentesCreate, PerguntasFrequentesUpdate, PerguntasFrequentesOut,
    VocabularioCreate, VocabularioUpdate, VocabularioOut
)

def _val(v):
    return None if v is None else v

def dynamic_update(conn: sqlite3.Connection, table: str, pk_name: str, pk_value: Any, data: Dict[str, Any]) -> int:
    """
    Atualiza apenas campos não-None dinamicamente. Retorna rowcount.
    """
    # remove keys that are None or empty and ignore primary key if present
    updates = []
    params = []
    for k, v in data.items():
        if v is None:
            continue
        if k == pk_name:
            continue
        updates.append(f"{k} = ?")
        params.append(v)
    if not updates:
        return 0
    params.append(pk_value)
    sql = f"UPDATE {table} SET {', '.join(updates)} WHERE {pk_name} = ?"
    cur = conn.execute(sql, params)
    conn.commit()
    return cur.rowcount

# Clientes
def create_cliente(cliente: ClienteCreate, conn: sqlite3.Connection) -> Dict[str, Any]:
    cur = conn.execute(
        "INSERT INTO Cliente (nome, canal, telefone, user_ig) VALUES (?, ?, ?, ?)",
        (cliente.nome, _val(cliente.canal), _val(cliente.telefone), _val(cliente.user_ig)),
    )
    conn.commit()
    cliente_id = cur.lastrowid
    return get_cliente(cliente_id, conn)

def get_cliente(cliente_id: int, conn: sqlite3.Connection) -> Dict[str, Any]:
    row = conn.execute("SELECT * FROM Cliente WHERE cliente_id = ?", (cliente_id,)).fetchone()
    if not row:
        raise HTTPException(404, "Cliente não encontrado")
    return dict(row)

def list_clientes(conn: sqlite3.Connection) -> List[Dict[str, Any]]:
    rows = conn.execute("SELECT * FROM Cliente").fetchall()
    return [dict(r) for r in rows]

def update_cliente(cliente_id: int, cliente: Dict[str, Any], conn: sqlite3.Connection) -> Dict[str, Any]:
    # cliente pode ser pydantic dict ou dict; garantir dict
    data = cliente.dict() if hasattr(cliente, "dict") else dict(cliente)
    rc = dynamic_update(conn, "Cliente", "cliente_id", cliente_id, data)
    if rc == 0:
        raise HTTPException(404, "Cliente não encontrado ou nada para atualizar")
    return get_cliente(cliente_id, conn)

def delete_cliente(cliente_id: int, conn: sqlite3.Connection) -> Dict[str, bool]:
    cur = conn.execute("DELETE FROM Cliente WHERE cliente_id = ?", (cliente_id,))
    conn.commit()
    if cur.rowcount == 0:
        raise HTTPException(404, "Cliente não encontrado")
    return {"ok": True}

# Vocabulário

def create_vocabulario(vocabulario: VocabularioCreate, conn: sqlite3.Connection) -> Dict[str, Any]:
    cur = conn.execute(
        "INSERT INTO Vocabulario (termo) VALUES (?)",
        (vocabulario.termo),
    )
    conn.commit()
    vocabulario_id = cur.lastrowid
    return get_vocabulario(vocabulario_id, conn)

def get_vocabulario(vocabulario_id: int, conn: sqlite3.Connection) -> Dict[str, Any]:
    row = conn.execute("SELECT * FROM Vocabulario WHERE vocabulario_id = ?", (vocabulario_id)).fetchone()
    if not row:
        raise HTTPException(404, "Vocabulário não encontrado")
    return dict(row)

def list_vocabulario(conn: sqlite3.Connection) -> List[Dict[str, Any]]:
    rows = conn.execute("SELECT * FROM Vocabulario").fetchall()
    return [dict(r) for r in rows]

def update_vocabulario(vocabulario_id: int, vocabulario: Dict[str, Any], conn: sqlite3.Connection) -> Dict[str, Any]:
    data = vocabulario.dict() if hasattr(vocabulario, "dict") else dict(vocabulario)
    rc = dynamic_update(conn, "Vocabulario", "vocabulario_id", vocabulario_id, data)
    if rc == 0:
        raise HTTPException(404, "Vocabulário não encontrado ou nada para atualizar")
    return get_vocabulario(vocabulario_id, conn) 

def delete_vocabulario(vocabulario_id: int, conn: sqlite3.Connection) -> Dict[str, bool]:
    cur = conn.execute("DELETE FROM Vocabulario WHERE vocabulario_id = ?", (vocabulario_id))
    conn.commit()
    if cur.rowcount == 0:
        raise HTTPException(404, "Vocabulário não encontrado")
    return {"ok": True}

# Perguntas Frequentes
def create_perguntas_frequentes(pergunta: PerguntasFrequentesCreate, conn: sqlite3.Connection) -> Dict[str, Any]:
    cur = conn.execute(
        "INSERT INTO Perguntas_frequentes (numero, categoria_segmentacao, pergunta, resposta) VALUES (?, ?, ?, ?)",
        (pergunta.numero, pergunta.categoria_segmentacao, pergunta.pergunta, pergunta.resposta)
    )
    conn.commit()
    perguntas_frequentes_id = cur.lastrowid
    return get_perguntas_frequentes(perguntas_frequentes_id, conn)

def get_perguntas_frequentes(perguntas_frequentes_id: int, conn: sqlite3.Connection) -> Dict[str, Any]:
    row = conn.execute("SELECT * FROM Perguntas_frequentes WHERE perguntas_frequentes_id = ?", (perguntas_frequentes_id,)).fetchone()
    if not row:
        raise HTTPException(404, "Pergunta não encontrada")
    return dict(row)

def list_perguntas_frequentes(conn: sqlite3.Connection) -> List[Dict[str, Any]]:
    rows = conn.execute("SELECT * FROM Perguntas_frequentes").fetchall()
    return [dict(r) for r in rows]

def update_perguntas_frequentes(perguntas_frequentes_id: int, pergunta: Dict[str, Any], conn: sqlite3.Connection) -> Dict[str, Any]:
    data = pergunta.dict() if hasattr(pergunta, "dict") else dict(cliente)
    rc = dynamic_update(conn, "Perguntas_frequentes", "perguntas_frequentes_id", perguntas_frequentes_id, data)
    if rc == 0:
        raise HTTPException(404, "Pergunta não encontrada ou nada para atualizar")
    return get_perguntas_frequentes(perguntas_frequentes_id, conn)

def delete_perguntas_frequentes(perguntas_frequentes_id: int, conn: sqlite3.Connection) -> Dict[str, bool]:
    cur = conn.execute("DELETE FROM Perguntas_frequentes WHERE perguntas_frequentes_id = ?", (perguntas_frequentes_id,))
    conn.commit()
    if cur.rowcount == 0:
        raise HTTPException(404, "Pergunta não encontrada")
    return {"ok": True}

# Pedidos
def create_pedido(pedido: PedidoCreate, conn: sqlite3.Connection) -> Dict[str, Any]:
    cur = conn.execute(
        """
        INSERT INTO Pedidos (cliente_id, data_pedido, status, valor_total)
        VALUES (?, COALESCE(?, CURRENT_TIMESTAMP), ?, ?)
        """,
        (pedido.cliente_id, _val(pedido.data_pedido), _val(pedido.status), _val(pedido.valor_total)),
    )
    conn.commit()
    pedido_id = cur.lastrowid
    return get_pedido(pedido_id, conn)

def get_pedido(pedido_id: int, conn: sqlite3.Connection) -> Dict[str, Any]:
    row = conn.execute("SELECT * FROM Pedidos WHERE pedido_id = ?", (pedido_id,)).fetchone()
    if not row:
        raise HTTPException(404, "Pedido não encontrado")
    return dict(row)

def list_pedidos(conn: sqlite3.Connection) -> List[Dict[str, Any]]:
    rows = conn.execute("SELECT * FROM Pedidos").fetchall()
    return [dict(r) for r in rows]

def update_pedido(pedido_id: int, pedido: Dict[str, Any], conn: sqlite3.Connection) -> Dict[str, Any]:
    data = pedido.dict() if hasattr(pedido, "dict") else dict(pedido)
    rc = dynamic_update(conn, "Pedidos", "pedido_id", pedido_id, data)
    if rc == 0:
        raise HTTPException(404, "Pedido não encontrado ou nada para atualizar")
    return get_pedido(pedido_id, conn)

def delete_pedido(pedido_id: int, conn: sqlite3.Connection) -> Dict[str, bool]:
    cur = conn.execute("DELETE FROM Pedidos WHERE pedido_id = ?", (pedido_id,))
    conn.commit()
    if cur.rowcount == 0:
        raise HTTPException(404, "Pedido não encontrado")
    return {"ok": True}

# Produtos
def create_produto(produto: ProdutoCreate, conn: sqlite3.Connection) -> Dict[str, Any]:
    cur = conn.execute(
        """
        INSERT INTO Produtos (SKU, categoria, material, tamanhos_disponiveis, preco, quantidade_disponivel)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            produto.SKU, _val(produto.categoria), _val(produto.material), _val(produto.tamanhos_disponiveis),
            _val(produto.preco), _val(produto.quantidade_disponivel)
        ),
    )
    conn.commit()
    produto_id = cur.lastrowid
    return get_produto(produto_id, conn)

def get_produto(produto_id: int, conn: sqlite3.Connection) -> Dict[str, Any]:
    row = conn.execute("SELECT * FROM Produtos WHERE produto_id = ?", (produto_id,)).fetchone()
    if not row:
        raise HTTPException(404, "Produto não encontrado")
    return dict(row)

def list_produtos(conn: sqlite3.Connection) -> List[Dict[str, Any]]:
    rows = conn.execute("SELECT * FROM Produtos").fetchall()
    return [dict(r) for r in rows]

def update_produto(produto_id: int, produto: Dict[str, Any], conn: sqlite3.Connection) -> Dict[str, Any]:
    data = produto.dict() if hasattr(produto, "dict") else dict(produto)
    rc = dynamic_update(conn, "Produtos", "produto_id", produto_id, data)
    if rc == 0:
        raise HTTPException(404, "Produto não encontrado ou nada para atualizar")
    return get_produto(produto_id, conn)

def delete_produto(produto_id: int, conn: sqlite3.Connection) -> Dict[str, bool]:
    cur = conn.execute("DELETE FROM Produtos WHERE produto_id = ?", (produto_id,))
    conn.commit()
    if cur.rowcount == 0:
        raise HTTPException(404, "Produto não encontrado")
    return {"ok": True}

# Itens_pedido
def create_item_pedido(item: ItemPedidoCreate, conn: sqlite3.Connection) -> Dict[str, Any]:
    cur = conn.execute(
        """
        INSERT INTO Itens_pedido (pedido_id, produto_id, quantidade, preco_unitario)
        VALUES (?, ?, ?, ?)
        """,
        (item.pedido_id, item.produto_id, item.quantidade, item.preco_unitario),
    )
    conn.commit()
    item_id = cur.lastrowid
    return get_item_pedido(item_id, conn)

def get_item_pedido(item_id: int, conn: sqlite3.Connection) -> Dict[str, Any]:
    row = conn.execute("SELECT * FROM Itens_pedido WHERE item_id = ?", (item_id,)).fetchone()
    if not row:
        raise HTTPException(404, "Item do pedido não encontrado")
    return dict(row)

def list_itens_pedido(conn: sqlite3.Connection) -> List[Dict[str, Any]]:
    rows = conn.execute("SELECT * FROM Itens_pedido").fetchall()
    return [dict(r) for r in rows]

def update_item_pedido(item_id: int, item: Dict[str, Any], conn: sqlite3.Connection) -> Dict[str, Any]:
    data = item.dict() if hasattr(item, "dict") else dict(item)
    rc = dynamic_update(conn, "Itens_pedido", "item_id", item_id, data)
    if rc == 0:
        raise HTTPException(404, "Item do pedido não encontrado ou nada para atualizar")
    return get_item_pedido(item_id, conn)

def delete_item_pedido(item_id: int, conn: sqlite3.Connection) -> Dict[str, bool]:
    cur = conn.execute("DELETE FROM Itens_pedido WHERE item_id = ?", (item_id,))
    conn.commit()
    if cur.rowcount == 0:
        raise HTTPException(404, "Item do pedido não encontrado")
    return {"ok": True}

# Parceiros
def create_parceiro(parceiro: ParceiroCreate, conn: sqlite3.Connection) -> Dict[str, Any]:
    cur = conn.execute(
        "INSERT INTO Parceiros (nome, endereco, politica_devolucao, prazo_entrega) VALUES (?, ?, ?, ?)",
        (_val(parceiro.nome), _val(parceiro.endereco), _val(parceiro.politica_devolucao), _val(parceiro.prazo_entrega)),
    )
    conn.commit()
    parceiro_id = cur.lastrowid
    return get_parceiro(parceiro_id, conn)

def get_parceiro(parceiro_id: int, conn: sqlite3.Connection) -> Dict[str, Any]:
    row = conn.execute("SELECT * FROM Parceiros WHERE parceiro_id = ?", (parceiro_id,)).fetchone()
    if not row:
        raise HTTPException(404, "Parceiro não encontrado")
    return dict(row)

def list_parceiros(conn: sqlite3.Connection) -> List[Dict[str, Any]]:
    rows = conn.execute("SELECT * FROM Parceiros").fetchall()
    return [dict(r) for r in rows]

def update_parceiro(parceiro_id: int, parceiro: Dict[str, Any], conn: sqlite3.Connection) -> Dict[str, Any]:
    data = parceiro.dict() if hasattr(parceiro, "dict") else dict(parceiro)
    rc = dynamic_update(conn, "Parceiros", "parceiro_id", parceiro_id, data)
    if rc == 0:
        raise HTTPException(404, "Parceiro não encontrado ou nada para atualizar")
    return get_parceiro(parceiro_id, conn)

def delete_parceiro(parceiro_id: int, conn: sqlite3.Connection) -> Dict[str, bool]:
    cur = conn.execute("DELETE FROM Parceiros WHERE parceiro_id = ?", (parceiro_id,))
    conn.commit()
    if cur.rowcount == 0:
        raise HTTPException(404, "Parceiro não encontrado")
    return {"ok": True}

# Intenções
def create_intencao(intencao: IntencaoCreate, conn: sqlite3.Connection) -> Dict[str, Any]:
    cur = conn.execute(
        """
        INSERT INTO Intencoes (mensagem, cliente_id, timestamp, intencao, status_processamento, pedido_id, produto_id)
        VALUES (?, ?, COALESCE(?, CURRENT_TIMESTAMP), ?, COALESCE(?, 'pendente'), ?, ?)
        """,
        (_val(intencao.mensagem), _val(intencao.cliente_id), _val(intencao.timestamp), _val(intencao.intencao),
         _val(intencao.status_processamento), _val(intencao.pedido_id), _val(intencao.produto_id)),
    )
    conn.commit()
    intencao_id = cur.lastrowid
    return get_intencao(intencao_id, conn)

def get_intencao(intencao_id: int, conn: sqlite3.Connection) -> Dict[str, Any]:
    row = conn.execute("SELECT * FROM Intencoes WHERE intencao_id = ?", (intencao_id,)).fetchone()
    if not row:
        raise HTTPException(404, "Intenção não encontrada")
    return dict(row)

def list_intencoes(conn: sqlite3.Connection) -> List[Dict[str, Any]]:
    rows = conn.execute("SELECT * FROM Intencoes").fetchall()
    return [dict(r) for r in rows]

def update_intencao(intencao_id: int, intencao: Dict[str, Any], conn: sqlite3.Connection) -> Dict[str, Any]:
    data = intencao.dict() if hasattr(intencao, "dict") else dict(intencao)
    rc = dynamic_update(conn, "Intencoes", "intencao_id", intencao_id, data)
    if rc == 0:
        raise HTTPException(404, "Intenção não encontrada ou nada para atualizar")
    return get_intencao(intencao_id, conn)

def delete_intencao(intencao_id: int, conn: sqlite3.Connection) -> Dict[str, bool]:
    cur = conn.execute("DELETE FROM Intencoes WHERE intencao_id = ?", (intencao_id,))
    conn.commit()
    if cur.rowcount == 0:
        raise HTTPException(404, "Intenção não encontrada")
    return {"ok": True}