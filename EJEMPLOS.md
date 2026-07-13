# 📖 Ejemplos de Uso y Extensión

## Ejemplos de Uso en Consola

### Ejemplo 1: Cálculos Simples

```
👤 Tú: ¿Cuánto es 5 más 3?
[🤖 Agente pensando...]
[🔧 Ejecutando tool: calculator]
🤖 Agente: ✅ Resultado: 5 + 3 = 8
```

### Ejemplo 2: Operaciones Complejas

```
👤 Tú: Calcula (100 + 50) * 2
[🤖 Agente pensando...]
[🔧 Ejecutando tool: calculator]
🤖 Agente: ✅ Resultado: (100 + 50) * 2 = 300
```

### Ejemplo 3: Búsqueda en Internet

```
👤 Tú: ¿Cuál es la capital de Francia?
[🤖 Agente pensando...]
[🔧 Ejecutando tool: search_internet]
🤖 Agente: 📚 Resultados para '¿Cuál es la capital de Francia?':

1. **Capital of France - Wikipedia**
   France is a country in Western Europe. Paris is the capital and 
   largest city of France...
   🔗 https://en.wikipedia.org/wiki/Paris

2. **Paris, France**
   Paris is the capital city of France, located on the Seine River in 
   northern France...
   🔗 https://www.britannica.com/place/Paris
```

### Ejemplo 4: Búsqueda Complejas

```
👤 Tú: Investiga sobre el cambio climático
[🤖 Agente pensando...]
[🔧 Ejecutando tool: search_internet]
🤖 Agente: 📚 Resultados para 'Investiga sobre el cambio climático':
[muestra múltiples resultados]
```

### Ejemplo 5: Preguntas Mixtas

```
👤 Tú: Si tengo 10 manzanas y compro 5 más, ¿cuántas tengo?
[🤖 Agente pensando...]
[🔧 Ejecutando tool: calculator]
🤖 Agente: ✅ Resultado: 10 + 5 = 15

Tendrías 15 manzanas en total.
```

---

## Cómo Crear una Nueva Tool

### Ejemplo: Weather Tool (Herramienta de Clima)

#### Paso 1: Crear `tools/weather.py`

```python
import requests
from typing import Optional


def get_weather(city: str) -> dict:
    """
    Obtiene el clima de una ciudad usando Open-Meteo (API gratuita)

    Args:
        city: Nombre de la ciudad

    Returns:
        Diccionario con información del clima
    """
    try:
        # Obtener coordenadas de la ciudad
        geo_url = "https://geocoding-api.open-meteo.com/v1/search"
        geo_params = {"name": city, "count": 1, "language": "es"}
        geo_response = requests.get(geo_url, params=geo_params, timeout=10)
        geo_response.raise_for_status()

        results = geo_response.json().get("results", [])
        if not results:
            return {
                "status": "error",
                "city": city,
                "error": f"No se encontró la ciudad: {city}"
            }

        location = results[0]
        latitude = location["latitude"]
        longitude = location["longitude"]
        location_name = f"{location['name']}, {location.get('country', '')}"

        # Obtener clima
        weather_url = "https://api.open-meteo.com/v1/forecast"
        weather_params = {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,weather_code,wind_speed_10m",
            "timezone": "auto"
        }
        weather_response = requests.get(weather_url, params=weather_params, timeout=10)
        weather_response.raise_for_status()

        current_weather = weather_response.json().get("current", {})

        # Interpretar código de clima
        weather_codes = {
            0: "Despejado",
            1: "Mayormente despejado",
            2: "Parcialmente nublado",
            3: "Nublado",
            45: "Neblinoso",
            48: "Neblinoso con escarcha",
            51: "Llovizna ligera",
            53: "Llovizna moderada",
            55: "Llovizna densa",
            61: "Lluvia ligera",
            63: "Lluvia moderada",
            65: "Lluvia fuerte",
            71: "Nieve ligera",
            73: "Nieve moderada",
            75: "Nieve fuerte",
            77: "Copos de nieve",
            80: "Chubascos leves",
            81: "Chubascos moderados",
            82: "Chubascos violentos",
            85: "Chubascos de nieve leve",
            86: "Chubascos de nieve fuerte",
            95: "Tormenta",
            96: "Tormenta con granizo ligero",
            99: "Tormenta con granizo fuerte"
        }

        weather_code = current_weather.get("weather_code", 0)
        weather_description = weather_codes.get(weather_code, "Desconocido")

        return {
            "status": "success",
            "city": location_name,
            "temperature": current_weather.get("temperature_2m"),
            "temperature_unit": current_weather.get("temperature_2m_unit", "°C"),
            "weather": weather_description,
            "wind_speed": current_weather.get("wind_speed_10m"),
            "wind_speed_unit": current_weather.get("wind_speed_10m_unit", "km/h")
        }

    except requests.exceptions.Timeout:
        return {
            "status": "error",
            "city": city,
            "error": "Timeout al conectar con el servicio de clima"
        }
    except Exception as e:
        return {
            "status": "error",
            "city": city,
            "error": str(e)
        }


# Definición de la tool para el agente
WEATHER_TOOL_DEFINITION = {
    "name": "get_weather",
    "description": "Obtiene el clima actual de una ciudad. Úsalo cuando el usuario pregunte por el tiempo, clima, temperatura o condiciones meteorológicas.",
    "parameters": {
        "city": "string - nombre de la ciudad (ej: 'Madrid', 'Nueva York')"
    },
    "example_prompts": [
        "¿Qué clima hace en Madrid?",
        "¿Cuál es la temperatura en Nueva York?",
        "¿Va a llover en Barcelona?",
        "Dime el clima de Londres"
    ]
}
```

#### Paso 2: Actualizar `tools/__init__.py`

```python
from .search_internet import search_internet
from .calculator import calculator
from .weather import get_weather  # ← NUEVO

__all__ = ['search_internet', 'calculator', 'get_weather']  # ← AGREGAR
```

#### Paso 3: Actualizar `agents/main_agent.py`

**En imports:**
```python
from tools import search_internet, calculator, get_weather  # ← NUEVO
from tools.search_internet import SEARCH_TOOL_DEFINITION
from tools.calculator import CALCULATOR_TOOL_DEFINITION
from tools.weather import WEATHER_TOOL_DEFINITION  # ← NUEVO
```

**En `__init__`:**
```python
self.tools = {
    "search_internet": search_internet,
    "calculator": calculator,
    "get_weather": get_weather  # ← NUEVO
}

self.tool_definitions = {
    "search_internet": SEARCH_TOOL_DEFINITION,
    "calculator": CALCULATOR_TOOL_DEFINITION,
    "get_weather": WEATHER_TOOL_DEFINITION  # ← NUEVO
}
```

**En `_execute_tool`:**
```python
elif tool_name == "get_weather":
    result = tool_function(
        city=tool_input.get("city", "")
    )
```

**En `_format_tool_result`:**
```python
elif tool_name == "get_weather":
    if result.get("status") == "success":
        return (
            f"🌡️ Clima en {result.get('city')}:\n"
            f"   Temperatura: {result.get('temperature')}°C\n"
            f"   Clima: {result.get('weather')}\n"
            f"   Viento: {result.get('wind_speed')} km/h"
        )
    else:
        return f"❌ Error al obtener clima: {result.get('error')}"
```

#### Uso:
```
👤 Tú: ¿Qué clima hace en Madrid?
[🤖 Agente pensando...]
[🔧 Ejecutando tool: get_weather]
🤖 Agente: 🌡️ Clima en Madrid, Spain:
   Temperatura: 24°C
   Clima: Parcialmente nublado
   Viento: 12 km/h
```

---

## Ejemplo: Translation Tool (Herramienta de Traducción)

### Paso 1: Crear `tools/translator.py`

```python
import requests


def translate_text(text: str, target_language: str = "es") -> dict:
    """
    Traduce texto usando LibreTranslate (API gratuita)

    Args:
        text: Texto a traducir
        target_language: Idioma destino (ej: 'es', 'en', 'fr')

    Returns:
        Diccionario con traducción
    """
    try:
        url = "https://libretranslate.de/translate"
        payload = {
            "q": text,
            "source": "auto",
            "target": target_language
        }

        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()

        result = response.json()

        return {
            "status": "success",
            "original": text,
            "translated": result.get("translatedText", ""),
            "target_language": target_language
        }

    except Exception as e:
        return {
            "status": "error",
            "error": str(e)
        }


TRANSLATOR_TOOL_DEFINITION = {
    "name": "translate_text",
    "description": "Traduce texto a un idioma específico. Úsalo cuando el usuario pida traducir algo.",
    "parameters": {
        "text": "string - texto a traducir",
        "target_language": "string - código del idioma (es, en, fr, de, it, pt, ru, ja, zh, etc.)"
    },
    "example_prompts": [
        "Traduce 'Hello world' al español",
        "¿Cómo se dice 'gracias' en inglés?",
        "Traduce este texto al francés"
    ]
}
```

---

## Ejemplo: Diccionario Tool

```python
# tools/dictionary.py
import requests


def get_definition(word: str) -> dict:
    """Obtiene definición de una palabra en inglés"""
    try:
        url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}"
        response = requests.get(url, timeout=10)

        if response.status_code == 404:
            return {
                "status": "error",
                "word": word,
                "error": f"Palabra no encontrada: {word}"
            }

        response.raise_for_status()
        data = response.json()[0]

        definitions = []
        for meaning in data.get("meanings", []):
            for definition in meaning.get("definitions", [])[:2]:
                definitions.append({
                    "part_of_speech": meaning.get("partOfSpeech"),
                    "definition": definition.get("definition"),
                    "example": definition.get("example")
                })

        return {
            "status": "success",
            "word": word,
            "phonetic": data.get("phonetic", ""),
            "definitions": definitions
        }

    except Exception as e:
        return {
            "status": "error",
            "error": str(e)
        }


DICTIONARY_TOOL_DEFINITION = {
    "name": "get_definition",
    "description": "Obtiene la definición de una palabra en inglés.",
    "parameters": {
        "word": "string - palabra en inglés"
    },
    "example_prompts": [
        "¿Cuál es la definición de 'hello'?",
        "Qué significa 'serendipity'?"
    ]
}
```

---

## Patrón Template para Nuevas Tools

```python
# tools/nueva_tool.py

def nombre_de_tool(parametro1: str, parametro2: str = "default") -> dict:
    """
    Descripción breve de qué hace la tool

    Args:
        parametro1: Descripción del parámetro
        parametro2: Descripción del parámetro

    Returns:
        Diccionario con estructura:
        {
            "status": "success" | "error",
            "result": "...",
            "error": "..." (solo si status es error)
        }
    """
    try:
        # Lógica principal
        resultado = hacer_algo(parametro1, parametro2)

        return {
            "status": "success",
            "result": resultado
        }

    except Exception as e:
        return {
            "status": "error",
            "error": str(e)
        }


TOOL_NAME_DEFINITION = {
    "name": "nombre_de_tool",
    "description": "Descripción clara de qué hace. Úsalo cuando...",
    "parameters": {
        "parametro1": "type - descripción",
        "parametro2": "type - descripción (optional)"
    },
    "example_prompts": [
        "Ejemplo de pregunta que triggee esto",
        "Otro ejemplo"
    ]
}
```

---

## Tips para Crear Buenas Tools

### ✅ DO (Qué Hacer)

```python
# ✅ Validar entrada
if not city or len(city.strip()) == 0:
    return {"status": "error", "error": "Ciudad no puede estar vacía"}

# ✅ Usar timeouts
response = requests.get(url, timeout=10)

# ✅ Manejar excepciones específicas
except requests.exceptions.Timeout:
    return {"status": "error", "error": "Timeout de conexión"}
except requests.exceptions.ConnectionError:
    return {"status": "error", "error": "Error de conexión"}

# ✅ Retornar siempre diccionario con status
return {
    "status": "success",
    "result": resultado
}
```

### ❌ DON'T (Qué No Hacer)

```python
# ❌ No dejar parámetros sin validar
def mi_tool(x):  # ¿Qué espera x?
    return x * 2  # ¿Qué pasa si x no es número?

# ❌ No incluir toda la lógica en el agente
# La lógica debe estar en la tool, no en _execute_tool

# ❌ No retornar tipos diferentes
# Siempre retorna dict, nunca str o None

# ❌ No olvidar el description en DEFINITION
# El agente necesita saber qué hace para decidir usarla
```

---

## Testing Manual de Tools

```python
# test_tools.py (puedes correr esto manualmente)

from tools import calculator, search_internet

# Test calculator
print("=== TEST CALCULATOR ===")
print(calculator("5 + 3"))
print(calculator("10 * 2"))
print(calculator("100 / 4"))

# Test search
print("\n=== TEST SEARCH ===")
print(search_internet("Python programming"))
```

---

**Actualizado**: 2026-07-13  
**Versión**: 1.0
