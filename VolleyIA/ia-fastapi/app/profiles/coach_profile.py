def obtener_perfil(usuario_id, nombre=None):
    return {
        "nombre": nombre or "Entrenador",
        "rol": "Entrenador",
        "deporte": "Voleibol",
        "equipo": "VolleyScan",
        "categoria": "Juvenil",
        "nivel": "Intermedio",
        "filosofia": (
            "El entrenamiento debe centrarse en la técnica,"
            " el desarrollo físico, la inteligencia táctica,"
            " la disciplina y el crecimiento continuo."
        ),
        "objetivos": [
            "Mejorar el salto",
            "Reducir errores",
            "Optimizar la recepción",
            "Mejorar el ataque",
            "Crear entrenamientos personalizados",
        ],
    }