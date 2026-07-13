import re
import math
from typing import Union, List

# Funciones matemáticas permitidas dentro de las expresiones
ALLOWED_FUNCTIONS = {
    "sqrt": math.sqrt,
    "abs": abs,
    "round": round,
    "pow": pow,
}


def calculator(expression: str) -> dict:
    """
    Realiza operaciones matemáticas: suma, resta, multiplicación, división,
    potencias (**) y raíz cuadrada (sqrt)

    Args:
        expression: Expresión matemática (ej: "5 + 3", "10 * 2", "sqrt(64)", "2 ** 3")

    Returns:
        Diccionario con el resultado de la operación
    """
    try:
        # Limpiar la expresión
        expression = expression.strip()

        # Verificar que solo contiene números, operadores, espacios y letras (para funciones)
        if not re.match(r'^[\d\s+\-*/(),.a-zA-Z_]*$', expression):
            return {
                "status": "error",
                "expression": expression,
                "error": "Expresión contiene caracteres no permitidos",
                "allowed_chars": "0-9, +, -, *, /, **, (), sqrt, abs, round, pow"
            }

        # Verificar que las palabras usadas son funciones permitidas
        words = re.findall(r'[a-zA-Z_]+', expression)
        for word in words:
            if word not in ALLOWED_FUNCTIONS:
                return {
                    "status": "error",
                    "expression": expression,
                    "error": f"Función no permitida: '{word}'",
                    "allowed_functions": list(ALLOWED_FUNCTIONS.keys())
                }

        # Evaluar sin builtins y solo con las funciones permitidas
        result = eval(expression, {"__builtins__": None}, dict(ALLOWED_FUNCTIONS))

        # Verificar si el resultado es infinito
        if isinstance(result, float) and result == float('inf'):
            return {
                "status": "error",
                "expression": expression,
                "error": "Resultado infinito (posible división por cero)"
            }

        # Formatear resultado
        if isinstance(result, float):
            # Redondear a 2 decimales
            result = round(result, 2)

        return {
            "status": "success",
            "expression": expression,
            "result": result,
            "result_type": "float" if isinstance(result, float) else "int"
        }

    except ZeroDivisionError:
        return {
            "status": "error",
            "expression": expression,
            "error": "División por cero no permitida"
        }
    except SyntaxError:
        return {
            "status": "error",
            "expression": expression,
            "error": "Sintaxis inválida en la expresión"
        }
    except Exception as e:
        return {
            "status": "error",
            "expression": expression,
            "error": str(e)
        }


def parse_numbers_from_text(text: str) -> List[Union[int, float]]:
    """
    Extrae números de un texto
    Útil para procesar input del usuario como "suma 5 y 3"

    Args:
        text: Texto que contiene números

    Returns:
        Lista de números encontrados
    """
    numbers = re.findall(r'-?\d+(?:,\d+)?(?:\.\d+)?', text)
    result = []
    for num_str in numbers:
        num_str = num_str.replace(',', '.')
        try:
            if '.' in num_str:
                result.append(float(num_str))
            else:
                result.append(int(num_str))
        except ValueError:
            pass
    return result


# Esquema de la tool en formato estándar de tool-calling (Ollama / OpenAI).
# El modelo recibe este esquema y decide, por sí mismo, cuándo llamar la tool
# y con qué argumentos. Ya NO describimos la tool en el prompt de texto.
CALCULATOR_TOOL_DEFINITION = {
    "type": "function",
    "function": {
        "name": "calculator",
        "description": (
            "Realiza cálculos matemáticos: suma (+), resta (-), "
            "multiplicación (*), división (/), potencias (**) y raíz "
            "cuadrada (sqrt). Úsalo cuando haya que operar con números."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": (
                        "Expresión matemática a evaluar. "
                        "Ej: '5 + 3', '100 / 4', '(10 + 5) * 2', "
                        "'sqrt(64)', '2 ** 10'"
                    ),
                }
            },
            "required": ["expression"],
        },
    },
}
