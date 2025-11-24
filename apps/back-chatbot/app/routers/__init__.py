from fastapi import APIRouter

router = APIRouter()

from .clientes import router as clientes_router
from .pedidos import router as pedidos_router
from .produtos import router as produtos_router
from .itens_pedido import router as itens_pedido_router
from .parceiros import router as parceiros_router
from .intencoes import router as intencoes_router
from .perguntas_frequentes import router as perguntas_frequentes_router
from .vocabulario import router as vocabulario_router

router.include_router(clientes_router, prefix="/clientes", tags=["clientes"])
router.include_router(pedidos_router, prefix="/pedidos", tags=["pedidos"])
router.include_router(produtos_router, prefix="/produtos", tags=["produtos"])
router.include_router(itens_pedido_router, prefix="/itens-pedido", tags=["itens-pedido"])
router.include_router(parceiros_router, prefix="/parceiros", tags=["parceiros"])
router.include_router(intencoes_router, prefix="/intencoes", tags=["intencoes"])
router.include_router(perguntas_frequentes_router, prefix="/perguntas_frequentes", tags=["perguntas-frequentes"])
router.include_router(vocabulario_router, prefix="/vocabulario", tags=["vocabulario"])