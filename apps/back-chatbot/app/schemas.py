from typing import Optional
from pydantic import BaseModel, Field

class ClienteBase(BaseModel):
    nome: str
    canal: Optional[str] = None
    telefone: Optional[str] = None
    user_ig: Optional[str] = None

class ClienteCreate(ClienteBase):
    pass

class ClienteUpdate(BaseModel):
    nome: Optional[str] = None
    canal: Optional[str] = None
    telefone: Optional[str] = None
    user_ig: Optional[str] = None

class ClienteOut(ClienteBase):
    cliente_id: int

class VocabularioBase(BaseModel):
    termo: str

class VocabularioCreate(VocabularioBase):
    pass

class VocabularioUpdate(BaseModel):
    termo: str

class VocabularioOut(VocabularioBase):
    vocabulario_id: int

class PerguntasFrequentesBase(BaseModel):
    numero: int
    categoria_segmentacao: str
    pergunta: str
    resposta: str

class PerguntasFrequentesCreate(PerguntasFrequentesBase):
    pass

class PerguntasFrequentesUpdate(PerguntasFrequentesBase):
    numero: Optional[int] = None
    categoria_segmentacao: Optional[str] = None
    pergunta: Optional[str] = None
    resposta: Optional[str] = None

class PerguntasFrequentesOut(PerguntasFrequentesBase):
    perguntas_frequentes_id: int

class PedidoBase(BaseModel):
    cliente_id: Optional[int] = None
    data_pedido: Optional[str] = None
    status: Optional[str] = None
    valor_total: Optional[float] = None

class PedidoCreate(PedidoBase):
    cliente_id: int = Field(..., description="FK para Cliente")

class PedidoUpdate(PedidoBase):
    pass

class PedidoOut(PedidoBase):
    pedido_id: int

class ProdutoBase(BaseModel):
    SKU: str
    categoria: Optional[str] = None
    material: Optional[str] = None
    tamanhos_disponiveis: Optional[str] = None
    preco: Optional[float] = None
    quantidade_disponivel: Optional[int] = None

class ProdutoCreate(ProdutoBase):
    pass

class ProdutoUpdate(BaseModel):
    SKU: Optional[str] = None
    categoria: Optional[str] = None
    material: Optional[str] = None
    tamanhos_disponiveis: Optional[str] = None
    preco: Optional[float] = None
    quantidade_disponivel: Optional[int] = None

class ProdutoOut(ProdutoBase):
    produto_id: int

class ItemPedidoBase(BaseModel):
    pedido_id: int
    produto_id: int
    quantidade: int
    preco_unitario: float

class ItemPedidoCreate(ItemPedidoBase):
    pass

class ItemPedidoUpdate(BaseModel):
    pedido_id: Optional[int] = None
    produto_id: Optional[int] = None
    quantidade: Optional[int] = None
    preco_unitario: Optional[float] = None

class ItemPedidoOut(ItemPedidoBase):
    item_id: int

class ParceiroBase(BaseModel):
    nome: str
    endereco: Optional[str] = None
    politica_devolucao: Optional[str] = None
    prazo_entrega: Optional[str] = None

class ParceiroCreate(ParceiroBase):
    pass

class ParceiroUpdate(BaseModel):
    nome: Optional[str] = None
    endereco: Optional[str] = None
    politica_devolucao: Optional[str] = None
    prazo_entrega: Optional[str] = None

class ParceiroOut(ParceiroBase):
    parceiro_id: int

class IntencaoBase(BaseModel):
    mensagem: Optional[str] = None
    cliente_id: Optional[int] = None
    timestamp: Optional[str] = None
    intencao: Optional[str] = None
    status_processamento: Optional[str] = None
    pedido_id: Optional[int] = None
    produto_id: Optional[int] = None

class IntencaoCreate(IntencaoBase):
    pass

class IntencaoUpdate(IntencaoBase):
    pass

class IntencaoOut(IntencaoBase):
    intencao_id: int

# compat aliases esperadas por app.crud
Cliente = ClienteOut
Pedido = PedidoOut
Produto = ProdutoOut
ItemPedido = ItemPedidoOut
Parceiro = ParceiroOut
Intencao = IntencaoOut
PerguntasFrequentes = PerguntasFrequentesOut
Vocabulario = VocabularioOut