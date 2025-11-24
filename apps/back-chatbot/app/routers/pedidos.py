from fastapi import APIRouter, Depends
import sqlite3
from typing import List

from app.db import get_db
from app import crud
from app.schemas import PedidoCreate, PedidoUpdate, PedidoOut

router = APIRouter()

@router.post("", response_model=PedidoOut, name="create_new_pedido")
def create_pedido_endpoint(pedido: PedidoCreate, conn: sqlite3.Connection = Depends(get_db)):
    return crud.create_pedido(pedido, conn)

@router.get("", response_model=List[PedidoOut], name="read_pedidos")
def list_pedidos_endpoint(conn: sqlite3.Connection = Depends(get_db)):
    return crud.list_pedidos(conn)

@router.get("/{pedido_id}", response_model=PedidoOut, name="read_pedido")
def get_pedido_endpoint(pedido_id: int, conn: sqlite3.Connection = Depends(get_db)):
    return crud.get_pedido(pedido_id, conn)

@router.patch("/{pedido_id}", response_model=PedidoOut, name="update_existing_pedido")
def update_pedido_endpoint(pedido_id: int, pedido: PedidoUpdate, conn: sqlite3.Connection = Depends(get_db)):
    return crud.update_pedido(pedido_id, pedido, conn)

@router.delete("/{pedido_id}", name="delete_existing_pedido")
def delete_pedido_endpoint(pedido_id: int, conn: sqlite3.Connection = Depends(get_db)):
    return crud.delete_pedido(pedido_id, conn)