import logging
import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.api.chat import router as chat_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

app = FastAPI(
    title="VolleyScan IA",
    description="Asistente inteligente para entrenadores de voleibol",
    version="1.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router)


@app.get("/")
def inicio():
    return {
        "mensaje": "Bienvenido a VolleyScan IA",
        "estado": "Servidor funcionando correctamente",
    }


@app.get("/salud")
async def salud():
    """Verifica que la clave de Gemini esté configurada."""
    if not os.getenv("GEMINI_API_KEY"):
        raise HTTPException(status_code=503, detail="Falta GEMINI_API_KEY en el entorno")

    return {
        "proveedor": "gemini",
        "estado": "ok",
        "modelo": os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
    }
