from typing import Optional, Dict, List
from pydantic import BaseModel

class ChatbotResponse(BaseModel):
    resposta:str
