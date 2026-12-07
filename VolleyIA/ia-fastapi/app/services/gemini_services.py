import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

class GeminiError(Exception):
    pass

def _obtener_cliente() -> genai.Client:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise GeminiError("Falta la variable de entorno GEMINI_API_KEY")
    return genai.Client(api_key=api_key)

def _preparar_payload(mensajes: list[dict], opciones: dict | None = None):
    instruccion_sistema = None
    contenidos = []
    for m in mensajes:
        rol = m.get("role", "user")
        texto = m.get("content", "")
        if rol == "system":
            instruccion_sistema = texto
        else:
            rol_gemini = "model" if rol == "assistant" else "user"
            contenidos.append(
                types.Content(
                    role=rol_gemini,
                    parts=[types.Part.from_text(text=texto)],
                )
            )
    temp = (opciones or {}).get("temperature", 0.7)
    max_tokens = (opciones or {}).get("num_predict", 4000)
    config = types.GenerateContentConfig(
        system_instruction=instruccion_sistema,
        temperature=temp,
        max_output_tokens=max_tokens,
    )
    modelo = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    return modelo, contenidos, config

async def generar(mensajes: list[dict], opciones: dict | None = None, **kwargs) -> str:
    try:
        client = _obtener_cliente()
        modelo, contenidos, config = _preparar_payload(mensajes, opciones)
        respuesta = await client.aio.models.generate_content(
            model=modelo,
            contents=contenidos,
            config=config,
        )
        return (respuesta.text or "").strip()
    except Exception as e:
        raise GeminiError(f"Error consultando Gemini: {e}")

async def generar_stream(mensajes: list[dict], opciones: dict | None = None):
    try:
        client = _obtener_cliente()
        modelo, contenidos, config = _preparar_payload(mensajes, opciones)
        stream = await client.aio.models.generate_content_stream(
            model=modelo,
            contents=contenidos,
            config=config,
        )
        async for chunk in stream:
            if chunk.text:
                yield chunk.text
    except Exception as e:
        raise GeminiError(f"Error en stream de Gemini: {e}")
