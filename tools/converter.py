from typing import Union


# ---------------------------------------------------------------------------
# Tabla de unidades por categoría.
# Para longitud, masa y volumen usamos un "factor a unidad base":
#   valor_base = valor * factor        (ej: 1 km = 1000 m, factor = 1000)
# La temperatura NO es proporcional, así que se maneja aparte con fórmulas.
#
# Cada unidad lista sus ALIAS (cómo puede escribirla el usuario en es/en).
# ---------------------------------------------------------------------------
UNIT_CATEGORIES = {
    "longitud": {
        "base": "m",
        "units": {
            "m":  {"factor": 1.0,      "aliases": ["m", "metro", "metros", "meter", "meters"]},
            "km": {"factor": 1000.0,   "aliases": ["km", "kilometro", "kilometros", "kilómetro", "kilómetros", "kilometer", "kilometers"]},
            "cm": {"factor": 0.01,     "aliases": ["cm", "centimetro", "centimetros", "centímetro", "centímetros", "centimeter", "centimeters"]},
            "mm": {"factor": 0.001,    "aliases": ["mm", "milimetro", "milimetros", "milímetro", "milímetros", "millimeter", "millimeters"]},
            "mi": {"factor": 1609.344, "aliases": ["mi", "milla", "millas", "mile", "miles"]},
            "yd": {"factor": 0.9144,   "aliases": ["yd", "yarda", "yardas", "yard", "yards"]},
            "ft": {"factor": 0.3048,   "aliases": ["ft", "pie", "pies", "foot", "feet"]},
            "in": {"factor": 0.0254,   "aliases": ["in", "pulgada", "pulgadas", "inch", "inches"]},
        },
    },
    "masa": {
        "base": "kg",
        "units": {
            "kg": {"factor": 1.0,          "aliases": ["kg", "kilo", "kilos", "kilogramo", "kilogramos", "kilogram", "kilograms"]},
            "g":  {"factor": 0.001,        "aliases": ["g", "gramo", "gramos", "gram", "grams"]},
            "mg": {"factor": 0.000001,     "aliases": ["mg", "miligramo", "miligramos", "milligram", "milligrams"]},
            "lb": {"factor": 0.45359237,   "aliases": ["lb", "lbs", "libra", "libras", "pound", "pounds"]},
            "oz": {"factor": 0.028349523,  "aliases": ["oz", "onza", "onzas", "ounce", "ounces"]},
            "t":  {"factor": 1000.0,       "aliases": ["t", "ton", "tonelada", "toneladas", "tonne", "tonnes"]},
        },
    },
    "volumen": {
        "base": "l",
        "units": {
            "l":   {"factor": 1.0,      "aliases": ["l", "litro", "litros", "liter", "liters"]},
            "ml":  {"factor": 0.001,    "aliases": ["ml", "mililitro", "mililitros", "milliliter", "milliliters"]},
            "gal": {"factor": 3.785411, "aliases": ["gal", "galon", "galones", "galón", "gallon", "gallons"]},
        },
    },
}

# La temperatura se maneja aparte porque no es una simple multiplicación.
TEMPERATURE_ALIASES = {
    "c": ["c", "celsius", "centigrado", "centigrados", "centígrado", "centígrados", "°c"],
    "f": ["f", "fahrenheit", "°f"],
    "k": ["k", "kelvin"],
}


def _normalize_unit(unit: str) -> str:
    """Limpia el texto de una unidad para compararla con los alias"""
    return unit.strip().lower().replace("°", "").replace(".", "")


def _find_unit(unit: str):
    """
    Busca a qué categoría y unidad canónica corresponde el texto dado.

    Returns:
        (categoria, unidad_canonica) o (None, None) si no se encuentra
    """
    normalized = _normalize_unit(unit)

    # Buscar en temperatura
    for canonical, aliases in TEMPERATURE_ALIASES.items():
        if normalized in [_normalize_unit(a) for a in aliases]:
            return ("temperatura", canonical)

    # Buscar en las categorías proporcionales
    for category, data in UNIT_CATEGORIES.items():
        for canonical, info in data["units"].items():
            if normalized in [_normalize_unit(a) for a in info["aliases"]]:
                return (category, canonical)

    return (None, None)


def _convert_temperature(value: float, from_unit: str, to_unit: str) -> float:
    """Convierte temperatura usando fórmulas (pasando siempre por Celsius)"""
    # Primero llevar a Celsius
    if from_unit == "c":
        celsius = value
    elif from_unit == "f":
        celsius = (value - 32) * 5 / 9
    elif from_unit == "k":
        celsius = value - 273.15
    else:
        raise ValueError(f"Unidad de temperatura desconocida: {from_unit}")

    # Luego de Celsius a la unidad destino
    if to_unit == "c":
        return celsius
    elif to_unit == "f":
        return celsius * 9 / 5 + 32
    elif to_unit == "k":
        return celsius + 273.15
    else:
        raise ValueError(f"Unidad de temperatura desconocida: {to_unit}")


def converter(value: Union[float, int, str], from_unit: str, to_unit: str) -> dict:
    """
    Convierte un valor de una unidad a otra.
    Soporta longitud, masa, volumen y temperatura (en español e inglés).

    Args:
        value: Cantidad a convertir (ej: 5, 2.5)
        from_unit: Unidad de origen (ej: 'km', 'fahrenheit', 'kg')
        to_unit: Unidad de destino (ej: 'millas', 'celsius', 'libras')

    Returns:
        Diccionario con el resultado de la conversión
    """
    try:
        # Convertir value a número (el LLM puede mandarlo como string)
        try:
            value = float(value)
        except (ValueError, TypeError):
            return {
                "status": "error",
                "error": f"El valor '{value}' no es un número válido"
            }

        # Identificar ambas unidades
        from_category, from_canonical = _find_unit(from_unit)
        to_category, to_canonical = _find_unit(to_unit)

        if from_category is None:
            return {
                "status": "error",
                "error": f"Unidad de origen no reconocida: '{from_unit}'"
            }
        if to_category is None:
            return {
                "status": "error",
                "error": f"Unidad de destino no reconocida: '{to_unit}'"
            }

        # No se puede convertir entre categorías distintas (ej: km a kg)
        if from_category != to_category:
            return {
                "status": "error",
                "error": f"No se puede convertir de {from_category} ({from_unit}) a {to_category} ({to_unit})"
            }

        # Realizar la conversión
        if from_category == "temperatura":
            result = _convert_temperature(value, from_canonical, to_canonical)
        else:
            # Proporcional: pasar a unidad base y luego a destino
            units = UNIT_CATEGORIES[from_category]["units"]
            base_value = value * units[from_canonical]["factor"]
            result = base_value / units[to_canonical]["factor"]

        return {
            "status": "success",
            "value": value,
            "from_unit": from_canonical,
            "to_unit": to_canonical,
            "category": from_category,
            "result": round(result, 4)
        }

    except Exception as e:
        return {
            "status": "error",
            "error": str(e)
        }


# Esquema de la tool en formato estándar de tool-calling (Ollama / OpenAI).
CONVERTER_TOOL_DEFINITION = {
    "type": "function",
    "function": {
        "name": "converter",
        "description": (
            "Convierte unidades de longitud (km, m, cm, millas, pies, "
            "pulgadas), masa (kg, g, libras, onzas, toneladas), volumen "
            "(litros, ml, galones) y temperatura (celsius, fahrenheit, "
            "kelvin). Úsalo cuando el usuario pida convertir una cantidad."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "value": {
                    "type": "number",
                    "description": "La cantidad a convertir. Ej: 5, 2.5",
                },
                "from_unit": {
                    "type": "string",
                    "description": "Unidad de origen. Ej: 'km', 'fahrenheit', 'kg'",
                },
                "to_unit": {
                    "type": "string",
                    "description": "Unidad de destino. Ej: 'millas', 'celsius', 'libras'",
                },
            },
            "required": ["value", "from_unit", "to_unit"],
        },
    },
}
