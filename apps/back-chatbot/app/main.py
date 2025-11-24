from fastapi import FastAPI
from app.db import init_db
from app.routers import clientes, pedidos, produtos, itens_pedido, parceiros, intencoes, perguntas_frequentes, vocabulario

app = FastAPI()

# registrar routers com prefixos que os testes esperam
app.include_router(clientes.router, prefix="/clientes", tags=["clientes"])
app.include_router(pedidos.router, prefix="/pedidos", tags=["pedidos"])
app.include_router(produtos.router, prefix="/produtos", tags=["produtos"])
app.include_router(itens_pedido.router, prefix="/itens_pedido", tags=["itens_pedido"])
app.include_router(parceiros.router, prefix="/parceiros", tags=["parceiros"])
app.include_router(intencoes.router, prefix="/intencoes", tags=["intencoes"])
app.include_router(perguntas_frequentes.router, prefix="/perguntas_frequentes", tags=["perguntas_frequentes"])
app.include_router(vocabulario.router, prefix="/vocabulario", tags=["vocabulario"])

@app.on_event("startup")
def startup_event():
    init_db()

# Garantir DB inicializado também no import (útil para TestClient durante import)
init_db()