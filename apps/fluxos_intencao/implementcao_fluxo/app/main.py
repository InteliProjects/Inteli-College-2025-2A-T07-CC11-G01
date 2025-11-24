from fastapi import FastAPI
from app.routes import chatbot
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="B.IA - Curadobia",
    version="1.0",
    description="Backend do chatbot B.IA"
)

# Configuração de CORS (libera qualquer origem)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # permite qualquer origem
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(chatbot.router, prefix="/api")
