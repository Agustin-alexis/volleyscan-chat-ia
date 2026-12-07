"""
Resumen automÃ¡tico de conversaciones largas.

Cuando el historial supera el umbral, los mensajes antiguos se condensan
en un resumen corto. AsÃ­ el modelo "recuerda" toda la conversaciÃ³n sin
llenar la ventana de contexto (que es lo que vuelve lento a un modelo local).

Se ejecuta en segundo plano DESPUÃ‰S de responder, por lo que no aÃ±ade
latencia al entrenador.
"""

import logging

from app.config import settings
from app.memory.memory import (
    aplicar_resumen,
    tomar_snapshot_para_resumir,
)
from app.services.gemini_services import GeminiError as OllamaError, generar

logger = logging.getLogger("volleyscan.resumen")

_INSTRUCCION = """Eres un asistente que resume conversaciones entre un entrenador de voleibol y su asistente de IA.

Escribe un resumen breve (mÃ¡ximo 150 palabras) en espaÃ±ol, en viÃ±etas cortas.
Conserva SOLO datos Ãºtiles para conversaciones futuras:
- Nombres de jugadores, equipos y categorÃ­as mencionados.
- Objetivos, lesiones, limitaciones y decisiones del entrenador.
- Planes, rutinas o recomendaciones ya entregadas.
No inventes nada. No incluyas saludos ni frases de cortesÃ­a."""


async def comprimir_si_hace_falta(usuario_id: str) -> None:
    snapshot = tomar_snapshot_para_resumir(usuario_id)
    if snapshot is None:
        return

    antiguos, cantidad, resumen_previo = snapshot

    transcripcion = "\n".join(
        f"{'Entrenador' if m['role'] == 'user' else 'Asistente'}: {m['content']}"
        for m in antiguos
    )

    contenido = ""
    if resumen_previo:
        contenido += f"RESUMEN PREVIO:\n{resumen_previo}\n\n"
    contenido += f"CONVERSACIÃ“N NUEVA A INTEGRAR:\n{transcripcion}"

    try:
        resumen = await generar(
            [
                {"role": "system", "content": _INSTRUCCION},
                {"role": "user", "content": contenido},
            ],
            opciones={"temperature": 0.2, "num_predict": 300},
            modelo=settings.OLLAMA_MODELO_RAPIDO,
            reintentos=0,
        )
    except OllamaError as error:
        # Si falla, no se borra nada: se reintentarÃ¡ en el prÃ³ximo mensaje.
        logger.warning("No se pudo resumir la conversaciÃ³n de %s: %s", usuario_id, error)
        return

    resumen = resumen.strip()
    if resumen:
        aplicar_resumen(usuario_id, cantidad, resumen)
        logger.info("ConversaciÃ³n de %s comprimida (%s mensajes)", usuario_id, cantidad)
