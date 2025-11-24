from fastapi import APIRouter, Depends
import sqlite3
from typing import List

from app.db import get_db
from app import crud
from app.schemas import VocabularioCreate, VocabularioUpdate, VocabularioOut

router = APIRouter()

@router.post("", response_model=VocabularioOut, name="create_vocabulario_route")
def create_vocabulario_endpoint(vocabulario: VocabularioCreate, conn: sqlite3.Connection = Depends(get_db)):
    return crud.create_vocabulario(vocabulario, conn)

@router.get("", response_model=List[VocabularioOut], name="list_vocabulario_route")
def list_vocabulario_endpoint(conn: sqlite3.Connection = Depends(get_db)):
    return crud.list_vocabulario(conn)

@router.get("/{vocabulario_id}", response_model=VocabularioOut, name="get_vocabulario_route")
def get_vocabulario_endpoint(vocabulario_id: int, conn: sqlite3.Connection = Depends(get_db)):
    return crud.get_vocabulario(vocabulario_id, conn)

@router.patch("/{vocabulario_id}", response_model=VocabularioOut, name="update_vocabulario_route")
def update_vocabulario_endpoint(vocabulario_id: int, vocabulario: VocabularioUpdate, conn: sqlite3.Connection = Depends(get_db)):
    return crud.update_vocabulario(vocabulario_id, vocabulario, conn)

@router.delete("/{vocabulario_id}", name="delete_vocabulario_route")
def delete_vocabulario_endpoint(vocabulario_id: int, conn: sqlite3.Connection = Depends(get_db)):
    return crud.delete_vocabulario(vocabulario_id, conn)