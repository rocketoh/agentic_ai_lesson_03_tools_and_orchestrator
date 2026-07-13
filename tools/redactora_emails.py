"""
Tool: redactora_emails

Implementa el patrón de diseño REFLECTION:
    1. GENERAR  -> el redactor escribe un borrador del correo.
    2. EVALUAR  -> un evaluador califica el borrador contra una rúbrica de 5
                   elementos (0.0 a 5.0 cada uno) y da retroalimentación.
    3. MEJORAR  -> si el promedio no alcanza el umbral, el redactor hace una
                   segunda (y última) iteración usando esa retroalimentación.
    4. Se devuelve el mejor correo y se muestran ambos puntajes (ej: 4.78 -> 4.85).

Roles (dos "cerebros" que pueden ser distintos modelos):
    - redactor  -> escribe/mejora el correo (ideal: modelo open source, Llama).
    - evaluador -> juzga con criterio (ideal: modelo capaz, Claude).
"""

import json
import re
from typing import Optional
from utils import get_llm_client


# Rúbrica de 5 elementos. Cada uno se califica de 0.0 a 5.0.
RUBRICA = {
    "claridad": "El mensaje es claro y fácil de entender, sin ambigüedades.",
    "tono": "El tono es profesional y cortés (saludo y despedida apropiados).",
    "estructura": "Tiene estructura: saludo, cuerpo y cierre bien organizados.",
    "completitud": "Incluye toda la información necesaria para su propósito.",
    "concision": "Es conciso, va al punto y no tiene relleno innecesario.",
}

UMBRAL = 4.8          # promedio mínimo (de 5.0) para aprobar sin segunda iteración
MAX_ITERACIONES = 2   # una redacción inicial + una mejora como máximo

# Regla ANTI-INVENCIÓN: evita que el redactor rellene con datos falsos.
# Es clave para que la "completitud" no se logre a base de alucinar fechas,
# teléfonos o cifras que el usuario nunca dio.
REGLA_ANTI_INVENCION = (
    "REGLA IMPORTANTE: usa ÚNICAMENTE la información que se te proporciona. "
    "Si falta un dato (fecha, hora, teléfono, correo, precio, dirección, etc.), "
    "escribe un marcador claro entre corchetes como [FECHA POR CONFIRMAR] o "
    "[TELÉFONO DE CONTACTO], en vez de inventarlo. NUNCA inventes fechas, datos "
    "de contacto ni cifras. Escribe todo el correo en español."
)


# ----------------------------------------------------------------------
# Utilidades
# ----------------------------------------------------------------------
def _extraer_json(texto: str) -> Optional[dict]:
    """Extrae el primer objeto JSON {...} que aparezca en el texto."""
    match = re.search(r"\{.*\}", texto, re.DOTALL)
    if not match:
        return None
    try:
        return json.loads(match.group(0))
    except json.JSONDecodeError:
        return None


def _promedio(scores: dict) -> float:
    """Promedia las 5 notas de la rúbrica (0.0-5.0), redondeado a 2 decimales."""
    valores = []
    for criterio in RUBRICA:
        try:
            v = float(scores.get(criterio, 0))
        except (TypeError, ValueError):
            v = 0.0
        valores.append(max(0.0, min(5.0, v)))  # sujeto al rango 0-5
    return round(sum(valores) / len(valores), 2)


# ----------------------------------------------------------------------
# Los tres pasos del patrón Reflection
# ----------------------------------------------------------------------
def _redactar_borrador(redactor, descripcion: str) -> str:
    """Paso GENERAR: escribe el primer borrador del correo."""
    system = (
        "Eres un redactor profesional de correos electrónicos en español. "
        "Escribe correos claros, corteses y bien estructurados. "
        f"{REGLA_ANTI_INVENCION} "
        "Devuelve ÚNICAMENTE el correo (asunto y cuerpo), sin explicaciones."
    )
    user = f"Redacta un correo para lo siguiente:\n{descripcion}"
    respuesta = redactor.chat([
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ])
    return (respuesta.get("content") or "").strip()


def _mejorar_borrador(redactor, descripcion: str, borrador: str, feedback: str) -> str:
    """Paso MEJORAR: reescribe el correo aplicando la retroalimentación."""
    system = (
        "Eres un redactor profesional de correos en español. Vas a MEJORAR un "
        "correo existente aplicando la retroalimentación de un evaluador. "
        f"{REGLA_ANTI_INVENCION} "
        "Si la retroalimentación pide datos que no tienes (fechas, contacto), "
        "usa marcadores entre corchetes; no los inventes. "
        "Devuelve ÚNICAMENTE el correo mejorado, sin explicaciones."
    )
    user = (
        f"Objetivo del correo:\n{descripcion}\n\n"
        f"Correo actual:\n{borrador}\n\n"
        f"Retroalimentación del evaluador (aplícala):\n{feedback}\n\n"
        "Reescribe el correo mejorándolo según esa retroalimentación."
    )
    respuesta = redactor.chat([
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ])
    return (respuesta.get("content") or "").strip()


def _evaluar(evaluador, correo: str) -> dict:
    """
    Paso EVALUAR: califica el correo contra la rúbrica de 5 elementos.
    Devuelve {'scores': {...}, 'promedio': float, 'feedback': str}.
    """
    criterios = "\n".join(f"- {k}: {v}" for k, v in RUBRICA.items())
    system = (
        "Eres un evaluador experto de correos profesionales. Califica el correo "
        "del usuario de 0.0 a 5.0 (usa decimales) en cada criterio:\n"
        f"{criterios}\n\n"
        "IMPORTANTE sobre 'completitud': un correo con marcadores honestos como "
        "[FECHA POR CONFIRMAR] está BIEN. En cambio, si el correo INVENTA datos "
        "(fechas concretas, teléfonos o correos que no se pidieron), BAJA la nota "
        "y señálalo en el feedback: es peor inventar que dejar un marcador.\n\n"
        "Responde ÚNICAMENTE con un JSON válido, sin texto adicional, así:\n"
        '{"claridad": 4.5, "tono": 4.8, "estructura": 4.2, "completitud": 5.0, '
        '"concision": 4.6, "feedback": "qué mejorar, en 1-2 frases"}'
    )
    respuesta = evaluador.chat([
        {"role": "system", "content": system},
        {"role": "user", "content": correo},
    ])
    data = _extraer_json(respuesta.get("content") or "")

    if not data:
        # Si el evaluador no devolvió JSON válido, damos una nota neutral
        return {
            "scores": {k: 2.5 for k in RUBRICA},
            "promedio": 2.5,
            "feedback": "No se pudo evaluar automáticamente (respuesta no válida).",
        }

    return {
        "scores": {k: data.get(k, 0) for k in RUBRICA},
        "promedio": _promedio(data),
        "feedback": data.get("feedback", ""),
    }


# ----------------------------------------------------------------------
# Función principal de la tool
# ----------------------------------------------------------------------
def redactora_emails(descripcion: str, redactor=None, evaluador=None) -> dict:
    """
    Redacta un correo aplicando el patrón Reflection (generar -> evaluar ->
    mejorar). Muestra el paso 1 y el paso 2, y los puntajes de cada iteración.

    Args:
        descripcion: Qué debe decir el correo (ej: "pedir vacaciones a mi jefe").
        redactor:    Cliente LLM que escribe (por defecto, el proveedor de .env).
        evaluador:   Cliente LLM que califica (por defecto, el proveedor de .env).

    Returns:
        dict con el correo final, ambos puntajes y las iteraciones realizadas.
    """
    redactor = redactor or get_llm_client()
    evaluador = evaluador or get_llm_client()

    # -------- Iteración 1: GENERAR + EVALUAR --------
    print("\n" + "=" * 60)
    print("✍️  PASO 1 — Primera redacción")
    print("=" * 60)
    borrador1 = _redactar_borrador(redactor, descripcion)
    print(borrador1)

    eval1 = _evaluar(evaluador, borrador1)
    print("\n--- Evaluación (rúbrica de 5 elementos) ---")
    for criterio in RUBRICA:
        print(f"   {criterio:12s}: {eval1['scores'][criterio]}")
    print(f"   >>> PUNTAJE ITERACIÓN 1: {eval1['promedio']} / 5.0")
    print(f"   Retroalimentación: {eval1['feedback']}")

    # ¿Ya cumple el umbral? Entonces no hace falta iterar.
    if eval1["promedio"] >= UMBRAL:
        print(f"\n✅ El correo alcanzó el umbral ({UMBRAL}) en la primera iteración.")
        return {
            "status": "success",
            "correo_final": borrador1,
            "puntaje_1": eval1["promedio"],
            "puntaje_2": None,
            "iteraciones": 1,
        }

    # -------- Iteración 2: MEJORAR + EVALUAR --------
    print("\n" + "=" * 60)
    print(f"🔁 PASO 2 — Segunda redacción (mejora; no alcanzó {UMBRAL})")
    print("=" * 60)
    borrador2 = _mejorar_borrador(redactor, descripcion, borrador1, eval1["feedback"])
    print(borrador2)

    eval2 = _evaluar(evaluador, borrador2)
    print("\n--- Evaluación (rúbrica de 5 elementos) ---")
    for criterio in RUBRICA:
        print(f"   {criterio:12s}: {eval2['scores'][criterio]}")
    print(f"   >>> PUNTAJE ITERACIÓN 2: {eval2['promedio']} / 5.0")

    # Nos quedamos con la mejor de las dos redacciones
    mejor = borrador2 if eval2["promedio"] >= eval1["promedio"] else borrador1

    print("\n" + "=" * 60)
    print(f"📊 PROGRESIÓN DEL PUNTAJE:  {eval1['promedio']} -> {eval2['promedio']}")
    print("=" * 60)

    return {
        "status": "success",
        "correo_final": mejor,
        "puntaje_1": eval1["promedio"],
        "puntaje_2": eval2["promedio"],
        "iteraciones": 2,
    }


# Esquema de la tool (para el patrón orquestador que haremos después)
REDACTORA_TOOL_DEFINITION = {
    "type": "function",
    "function": {
        "name": "redactora_emails",
        "description": (
            "Redacta un correo electrónico profesional aplicando auto-mejora "
            "(patrón Reflection): escribe, se autoevalúa con una rúbrica y "
            "mejora si hace falta. Úsala cuando el usuario pida redactar o "
            "escribir un correo/email."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "descripcion": {
                    "type": "string",
                    "description": (
                        "Qué debe decir el correo y a quién va dirigido. "
                        "Ej: 'pedir vacaciones del 1 al 5 de agosto a mi jefe'"
                    ),
                }
            },
            "required": ["descripcion"],
        },
    },
}
