import asyncio
import logging
import os

import httpx

log = logging.getLogger("volleyscan.perfil")

BACKEND_URL = os.getenv("BACKEND_URL", "").rstrip("/")


async def _get(client: httpx.AsyncClient, ruta: str, token: str):
    try:
        r = await client.get(
            f"{BACKEND_URL}{ruta}",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10,
        )
        r.raise_for_status()
        return r.json()
    except Exception as error:
        log.warning("No se pudo leer %s: %s", ruta, error)
        return None


def _lista(data) -> list:
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        for clave in ("items", "results", "equipos", "deportistas", "data"):
            if isinstance(data.get(clave), list):
                return data[clave]
    return []


async def obtener_perfil(token: str) -> dict:
    perfil = {"rol": "Entrenador", "deporte": "Voleibol"}
    if not token or not BACKEND_URL:
        return perfil

    async with httpx.AsyncClient() as client:
        usuario, equipos, deportistas = await asyncio.gather(
            _get(client, "/usuario/perfil/", token),
            _get(client, "/ia/equipos", token),
            _get(client, "/ia/vinculos/deportistas", token),
        )

    if isinstance(usuario, dict):
        u = usuario.get("usuario") if isinstance(usuario.get("usuario"), dict) else usuario
        nombre = " ".join(filter(None, [u.get("nombre"), u.get("apellido")])).strip()
        if nombre:
            perfil["nombre"] = nombre

    nombres_equipos = [e.get("nombre") for e in _lista(equipos) if isinstance(e, dict) and e.get("nombre")]
    if nombres_equipos:
        perfil["equipos"] = nombres_equipos

    lista_dep = _lista(deportistas)
    if lista_dep:
        perfil["cantidad_deportistas"] = len(lista_dep)
        nombres = [d.get("nombre") for d in lista_dep if isinstance(d, dict) and d.get("nombre")]
        if nombres:
            perfil["deportistas"] = nombres[:15]

    return perfil