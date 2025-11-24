from fastapi import APIRouter, Depends
import sqlite3
from typing import List

from app.db import get_db
from app import crud
from app.schemas import ProdutoCreate, ProdutoUpdate, ProdutoOut

router = APIRouter()

@router.post("", response_model=ProdutoOut, name="create_produto_endpoint")
def create_produto_endpoint(produto: ProdutoCreate, conn: sqlite3.Connection = Depends(get_db)):
    return crud.create_produto(produto, conn)

@router.get("", response_model=List[ProdutoOut], name="list_produtos_endpoint")
def list_produtos_endpoint(conn: sqlite3.Connection = Depends(get_db)):
    return crud.list_produtos(conn)

@router.get("/{produto_id}", response_model=ProdutoOut, name="get_produto_endpoint")
def get_produto_endpoint(produto_id: int, conn: sqlite3.Connection = Depends(get_db)):
    return crud.get_produto(produto_id, conn)

@router.patch("/{produto_id}", response_model=ProdutoOut, name="update_produto_endpoint")
def update_produto_endpoint(produto_id: int, produto: ProdutoUpdate, conn: sqlite3.Connection = Depends(get_db)):
    return crud.update_produto(produto_id, produto, conn)

@router.delete("/{produto_id}", name="delete_produto_endpoint")
def delete_produto_endpoint(produto_id: int, conn: sqlite3.Connection = Depends(get_db)):
    return crud.delete_produto(produto_id, conn)