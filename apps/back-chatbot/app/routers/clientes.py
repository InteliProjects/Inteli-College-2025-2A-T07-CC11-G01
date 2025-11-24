from fastapi import APIRouter, Depends
import sqlite3
from typing import List

from app.db import get_db
from app import crud
from app.schemas import ClienteCreate, ClienteUpdate, ClienteOut

router = APIRouter()

@router.post("", response_model=ClienteOut, name="create_cliente_route")
def create_cliente_endpoint(cliente: ClienteCreate, conn: sqlite3.Connection = Depends(get_db)):
    return crud.create_cliente(cliente, conn)

@router.get("", response_model=List[ClienteOut], name="list_clientes_route")
def list_clientes_endpoint(conn: sqlite3.Connection = Depends(get_db)):
    return crud.list_clientes(conn)

@router.get("/{cliente_id}", response_model=ClienteOut, name="get_cliente_route")
def get_cliente_endpoint(cliente_id: int, conn: sqlite3.Connection = Depends(get_db)):
    return crud.get_cliente(cliente_id, conn)

@router.patch("/{cliente_id}", response_model=ClienteOut, name="update_cliente_route")
def update_cliente_endpoint(cliente_id: int, cliente: ClienteUpdate, conn: sqlite3.Connection = Depends(get_db)):
    return crud.update_cliente(cliente_id, cliente, conn)

@router.delete("/{cliente_id}", name="delete_cliente_route")
def delete_cliente_endpoint(cliente_id: int, conn: sqlite3.Connection = Depends(get_db)):
    return crud.delete_cliente(cliente_id, conn)