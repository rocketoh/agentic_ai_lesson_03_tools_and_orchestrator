import requests
from typing import Optional

from langdetect import detect_langs, DetectorFactory

# Semilla fija para que langdetect sea determinista (mismo texto -> mismo idioma)
DetectorFactory.seed = 0

# Palabras claramente españolas (sin colisión con el inglés). Sirven de atajo
# para queries cortos donde langdetect no tiene suficiente texto para acertar.
_SPANISH_HINTS = {
    "sonda", "que", "qué", "cuál", "cual", "cómo", "como", "información",
    "informacion", "dame", "sobre", "pirámide", "piramide", "sol", "luna",
    "tierra", "busca", "planeta", "estrella", "galaxia", "agujero", "país",
    "pais", "quién", "quien", "dónde", "donde",
}

# Idiomas romances: si langdetect detecta uno de estos, casi siempre es español
# escrito sin acentos (español y portugués/italiano se confunden fácilmente).
_ROMANCE_LANGS = {"es", "pt", "it", "ca", "gl", "ro"}


def detect_language(text: str) -> str:
    """
    Detecta si el texto está en español o inglés.

    Combina tres señales (de más fuerte a más débil):
    1. Caracteres o signos exclusivos del español (ñ, tildes, ¿, ¡).
    2. Palabras españolas inequívocas (útil para queries de 1-2 palabras).
    3. langdetect, tratando cualquier lengua romance como "lado español".

    Args:
        text: Texto a analizar

    Returns:
        'es' para español, 'en' para inglés
    """
    text_lower = text.lower()

    # 1. Señal definitiva: caracteres/signos propios del español
    if any(char in text_lower for char in "ñáéíóúü¿¡"):
        return "es"

    # 2. Palabras españolas inequívocas
    words = {w.strip(".,!?¿¡") for w in text_lower.split()}
    if words & _SPANISH_HINTS:
        return "es"

    # 3. langdetect con lenguas romances contando como español
    try:
        langs = detect_langs(text)
        es_score = sum(l.prob for l in langs if l.lang in _ROMANCE_LANGS)
        en_score = sum(l.prob for l in langs if l.lang == "en")
        if es_score > en_score:
            return "es"
        if en_score > 0:
            return "en"
    except Exception:
        # Texto vacío o no analizable: caer al idioma por defecto
        pass

    return "en"


def search_internet(query: str, max_results: int = 5, language: Optional[str] = None) -> dict:
    """
    Busca información en Wikipedia (disponible en múltiples idiomas)

    Args:
        query: Término de búsqueda (en inglés o español)
        max_results: Máximo número de resultados (default: 5)
        language: Idioma forzado ('es' o 'en'). Si es None, se autodetecta
                  del query. IMPORTANTE: el query suele venir reducido a
                  palabras clave, así que conviene pasar el idioma detectado
                  del texto ORIGINAL del usuario para mayor precisión.

    Returns:
        Diccionario con resultados de la búsqueda
    """
    try:
        # Usar el idioma indicado; si no, autodetectar del query (fallback)
        if language not in ('es', 'en'):
            language = detect_language(query)

        # Seleccionar lenguaje de Wikipedia
        wiki_lang = "es" if language == 'es' else "en"
        api_url = f"https://{wiki_lang}.wikipedia.org/w/api.php"

        # Wikipedia requiere un User-Agent identificable (sin él retorna 403)
        headers = {
            "User-Agent": "AgenteEducativo/1.0 (proyecto educativo; contacto: estudiante@example.com)"
        }

        # Búsqueda en Wikipedia
        search_params = {
            "action": "query",
            "list": "search",
            "srsearch": query,
            "format": "json",
            "srlimit": max_results
        }

        response = requests.get(api_url, params=search_params, headers=headers, timeout=10)
        response.raise_for_status()

        data = response.json()
        search_results = data.get("query", {}).get("search", [])

        if not search_results:
            return {
                "status": "success",
                "query": query,
                "results": [],
                "message": f"No se encontraron resultados para '{query}'"
            }

        # Procesar resultados
        results = []
        for item in search_results[:max_results]:
            # Obtener extracto de la página
            page_title = item.get("title", "")
            pageid = item.get("pageid", "")

            # Llamar API para obtener extracto
            extract_params = {
                "action": "query",
                "pageids": pageid,
                "prop": "extracts|info",
                "exintro": True,
                "explaintext": True,
                "format": "json"
            }

            extract_response = requests.get(api_url, params=extract_params, headers=headers, timeout=10)
            extract_data = extract_response.json()

            pages = extract_data.get("query", {}).get("pages", {})
            page_data = pages.get(str(pageid), {})

            extract = page_data.get("extract", item.get("snippet", ""))
            url = f"https://{wiki_lang}.wikipedia.org/wiki/{page_title.replace(' ', '_')}"

            results.append({
                "title": page_title,
                "body": extract[:300],
                "href": url
            })

        return {
            "status": "success",
            "query": query,
            "results_count": len(results),
            "results": results
        }

    except requests.exceptions.Timeout:
        return {
            "status": "error",
            "query": query,
            "error": "Timeout",
            "message": "Timeout al conectar con Wikipedia"
        }
    except requests.exceptions.ConnectionError:
        return {
            "status": "error",
            "query": query,
            "error": "Connection error",
            "message": "Error de conexión con Wikipedia"
        }
    except Exception as e:
        return {
            "status": "error",
            "query": query,
            "error": str(e),
            "message": f"Error al buscar: {str(e)}"
        }


# Esquema de la tool en formato estándar de tool-calling (Ollama / OpenAI).
# Nota: 'max_results' e idioma NO los pide el modelo; los fija el agente.
# El modelo solo necesita proponer el término de búsqueda.
SEARCH_TOOL_DEFINITION = {
    "type": "function",
    "function": {
        "name": "search_internet",
        "description": (
            "Busca información en Wikipedia. Úsalo cuando el usuario pida "
            "investigar, buscar o consultar datos sobre un tema."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": (
                        "Términos clave a buscar, usando las palabras del "
                        "usuario sin inventar. Ej: 'Voyager 1', "
                        "'fotosíntesis', 'México'"
                    ),
                }
            },
            "required": ["query"],
        },
    },
}
