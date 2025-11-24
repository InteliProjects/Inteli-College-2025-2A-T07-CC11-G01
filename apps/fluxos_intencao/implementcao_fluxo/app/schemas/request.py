from pydantic import BaseModel

class UserMessage(BaseModel):
    user_id: str   # identificador único do usuário
    messages: str   # mensagem enviada pelo usuário
