from fastapi import APIRouter, HTTPException, Depends
from typing import List
from app.schemas import IntencaoCreate, IntencaoOut, IntencaoUpdate
from app.crud import create_intencao, get_intencao, update_intencao, delete_intencao, list_intencoes
from app.db import get_db

router = APIRouter()

@router.post("/", response_model=IntencaoOut)
def create_intencao_endpoint(body: IntencaoCreate, conn=Depends(get_db)):
    return create_intencao(body, conn)

@router.get("/", response_model=List[IntencaoOut])
def list_intencao_endpoint(conn=Depends(get_db)):
    return list_intencoes(conn)

@router.get("/{intencao_id}", response_model=IntencaoOut)
def get_intencao_endpoint(intencao_id: int, conn=Depends(get_db)):
    intencao = get_intencao(intencao_id, conn)
    if not intencao:
        raise HTTPException(status_code=404, detail="Intenção não encontrada")
    return intencao

@router.patch("/{intencao_id}", response_model=IntencaoOut)
def update_intencao_endpoint(intencao_id: int, body: IntencaoUpdate, conn=Depends(get_db)):
    updated_intencao = update_intencao(intencao_id, body, conn)
    if not updated_intencao:
        raise HTTPException(status_code=404, detail="Intenção não encontrada ou nada para atualizar")
    return updated_intencao

@router.delete("/{intencao_id}")
def delete_intencao_endpoint(intencao_id: int, conn=Depends(get_db)):
    result = delete_intencao(intencao_id, conn)
    if not result:
        raise HTTPException(status_code=404, detail="Intenção não encontrada")
    return {"ok": True}