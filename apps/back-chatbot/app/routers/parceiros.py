from fastapi import APIRouter, HTTPException, Depends
from typing import List
from app.schemas import ParceiroCreate, ParceiroOut, ParceiroUpdate
from app.crud import create_parceiro, get_parceiro, update_parceiro, delete_parceiro, list_parceiros
from app.db import get_db

router = APIRouter()

@router.post("/", response_model=ParceiroOut)
def create_parceiro_endpoint(body: ParceiroCreate, conn=Depends(get_db)):
    return create_parceiro(body, conn)

@router.get("/", response_model=List[ParceiroOut])
def list_parceiros_endpoint(conn=Depends(get_db)):
    return list_parceiros(conn)

@router.get("/{parceiro_id}", response_model=ParceiroOut)
def get_parceiro_endpoint(parceiro_id: int, conn=Depends(get_db)):
    parceiro = get_parceiro(parceiro_id, conn)
    if not parceiro:
        raise HTTPException(status_code=404, detail="Parceiro não encontrado")
    return parceiro

@router.patch("/{parceiro_id}", response_model=ParceiroOut)
def update_parceiro_endpoint(parceiro_id: int, body: ParceiroUpdate, conn=Depends(get_db)):
    parceiro = update_parceiro(parceiro_id, body, conn)
    if not parceiro:
        raise HTTPException(status_code=404, detail="Parceiro não encontrado ou nada para atualizar")
    return parceiro

@router.delete("/{parceiro_id}")
def delete_parceiro_endpoint(parceiro_id: int, conn=Depends(get_db)):
    result = delete_parceiro(parceiro_id, conn)
    if not result:
        raise HTTPException(status_code=404, detail="Parceiro não encontrado")
    return {"ok": True}