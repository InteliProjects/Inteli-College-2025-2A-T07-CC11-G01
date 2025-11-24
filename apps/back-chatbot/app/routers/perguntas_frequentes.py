from fastapi import APIRouter, HTTPException, Depends
from typing import List
from app.schemas import ItemPedidoCreate, ItemPedidoOut, ItemPedidoUpdate
from app.db import get_db
import sqlite3

from app import crud
from app.schemas import PerguntasFrequentesCreate, PerguntasFrequentesUpdate, PerguntasFrequentesOut

router = APIRouter()

@router.post("", response_model=PerguntasFrequentesOut, name="create_perguntas_frequentes_route")
def create_perguntas_frequentes_endpoint(pergunta: PerguntasFrequentesCreate, conn: sqlite3.Connection = Depends(get_db)):
    return crud.create_cliente(pergunta, conn)

@router.get("", response_model=List[PerguntasFrequentesOut], name="list_perguntas_frequentes_route")
def list_perguntas_frequentes_endpoint(conn: sqlite3.Connection = Depends(get_db)):
    return crud.list_perguntas_frequentes(conn)

@router.get("/{perguntas_frequentes_id}", response_model=PerguntasFrequentesOut, name="get_perguntas_frequentes_route")
def get_perguntas_frequentes_endpoint(perguntas_frequentes_id: int, conn: sqlite3.Connection = Depends(get_db)):
    return crud.get_perguntas_frequentes(perguntas_frequentes_id, conn)

@router.patch("/{perguntas_frequentes_id}", response_model=PerguntasFrequentesOut, name="update_perguntas_frequentes_route")
def update_perguntas_frequentes_endpoint(perguntas_frequentes_id: int, pergunta: PerguntasFrequentesUpdate, conn: sqlite3.Connection = Depends(get_db)):
    return crud.update_perguntas_frequentes(perguntas_frequentes_id, pergunta, conn)

@router.delete("/{perguntas_frequentes_id}", name="delete_perguntas_frequentes_route")
def delete_perguntas_frequentes_endpoint(perguntas_frequentes_id: int, conn: sqlite3.Connection = Depends(get_db)):
    return crud.delete_perguntas_frequentes(perguntas_frequentes_id, conn)