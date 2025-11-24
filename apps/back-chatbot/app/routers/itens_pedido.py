from fastapi import APIRouter, HTTPException, Depends
from typing import List
from app.schemas import ItemPedidoCreate, ItemPedidoOut, ItemPedidoUpdate
from app.db import get_db
import sqlite3

router = APIRouter()

@router.post("/", response_model=ItemPedidoOut)
def create_item_pedido(body: ItemPedidoCreate, conn: sqlite3.Connection = Depends(get_db)):
    try:
        cur = conn.execute(
            """
            INSERT INTO Itens_pedido (pedido_id, produto_id, quantidade, preco_unitario)
            VALUES (?, ?, ?, ?)
            """,
            (body.pedido_id, body.produto_id, body.quantidade, body.preco_unitario),
        )
        conn.commit()
    except sqlite3.IntegrityError as e:
        raise HTTPException(400, f"Erro de integridade: {str(e)}")
    item_id = cur.lastrowid
    row = conn.execute("SELECT * FROM Itens_pedido WHERE item_id = ?", (item_id,)).fetchone()
    return dict(row)

@router.get("/", response_model=List[ItemPedidoOut])
def list_itens_pedido(conn: sqlite3.Connection = Depends(get_db)):
    rows = conn.execute("SELECT * FROM Itens_pedido").fetchall()
    return [dict(r) for r in rows]

@router.get("/{item_id}", response_model=ItemPedidoOut)
def get_item_pedido(item_id: int, conn: sqlite3.Connection = Depends(get_db)):
    row = conn.execute("SELECT * FROM Itens_pedido WHERE item_id = ?", (item_id,)).fetchone()
    if not row:
        raise HTTPException(404, "Item do pedido não encontrado")
    return dict(row)

@router.patch("/{item_id}", response_model=ItemPedidoOut)
def update_item_pedido(item_id: int, body: ItemPedidoUpdate, conn: sqlite3.Connection = Depends(get_db)):
    data = {k: v for k, v in body.model_dump().items() if v is not None}
    if not data:
        row = conn.execute("SELECT * FROM Itens_pedido WHERE item_id = ?", (item_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Item do pedido não encontrado")
        return dict(row)
    try:
        rc = dynamic_update(conn, "Itens_pedido", "item_id", item_id, data)
    except sqlite3.IntegrityError as e:
        raise HTTPException(400, f"Erro de integridade: {str(e)}")
    if rc == 0:
        raise HTTPException(404, "Item do pedido não encontrado")
    row = conn.execute("SELECT * FROM Itens_pedido WHERE item_id = ?", (item_id,)).fetchone()
    return dict(row)

@router.delete("/{item_id}")
def delete_item_pedido(item_id: int, conn: sqlite3.Connection = Depends(get_db)):
    cur = conn.execute("DELETE FROM Itens_pedido WHERE item_id = ?", (item_id,))
    conn.commit()
    if cur.rowcount == 0:
        raise HTTPException(404, "Item do pedido não encontrado")
    return {"ok": True}