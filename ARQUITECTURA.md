# 🏗️ Arquitectura del Proyecto - Agente con Tools

## Diagrama de Flujo General

```
┌─────────────────────────────────────────────────────────────────┐
│                    CONSOLA (Usuario)                            │
│                  "¿Cuánto es 5 + 3?"                            │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                    AGENTE PRINCIPAL                             │
│                (agents/main_agent.py)                           │
│                                                                  │
│  1. Recibe input del usuario                                   │
│  2. Prepara prompt del sistema con info de tools              │
│  3. Envía a Ollama para análisis                              │
│  4. Ollama decide qué tool usar (o responder directo)         │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
              ┌──────────────────────┐
              │   ¿Ollama decide?    │
              └──────┬───────────────┘
                     │
        ┌────────────┼────────────┐
        │            │            │
        ▼            ▼            ▼
    Calcular   Buscar Internet  Responder
                                Directo
        │            │            │
        └────────────┼────────────┘
                     │
                     ▼
         ┌──────────────────────┐
         │  Ejecutar Tool       │
         │  (tools/*.py)        │
         └──────┬───────────────┘
                │
                ▼
         ┌──────────────────────┐
         │  Formatear Resultado │
         └──────┬───────────────┘
                │
                ▼
         ┌──────────────────────┐
         │  Mostrar en Consola  │
         │  "✅ 5 + 3 = 8"      │
         └──────────────────────┘
```

## Componentes Principales

### 1. **UTILS** - Capa de LLM
```
utils/
├── llm.py (OllamaClient)
│   ├── __init__(model, base_url)
│   ├── generate(prompt, system_prompt)
│   └── chat(messages, system_prompt)
│
└── __init__.py
```

**Responsabilidades:**
- Conectarse a Ollama en localhost:11434
- Enviar prompts y recibir respuestas
- Manejar errores de conexión

**Ejemplo:**
```python
client = OllamaClient(model="mistral:latest")
response = client.generate("Cuéntame un chiste")
```

---

### 2. **TOOLS** - Herramientas Disponibles

```
tools/
├── search_internet.py
│   ├── search_internet(query, max_results)
│   ├── SEARCH_TOOL_DEFINITION (metadatos)
│   └── parse_numbers_from_text() (helper)
│
├── calculator.py
│   ├── calculator(expression)
│   ├── parse_numbers_from_text() (helper)
│   └── CALCULATOR_TOOL_DEFINITION (metadatos)
│
└── __init__.py
```

**Responsabilidades:**
- Ejecutar operaciones específicas
- Retornar resultados en formato JSON
- Definir metadatos para el agente (qué hacen, parámetros, ejemplos)

**Estructura de respuesta:**
```json
{
    "status": "success" | "error",
    "result": "...",
    "error": "..."
}
```

---

### 3. **AGENTS** - Lógica de Decisión

```
agents/
├── main_agent.py
│   ├── Agent (clase principal)
│   │   ├── __init__(model)
│   │   ├── _build_system_prompt()
│   │   ├── process_user_input(input)
│   │   ├── _execute_tool(action_data)
│   │   ├── _format_tool_result()
│   │   └── chat(input)
│   │
└── __init__.py
```

**Responsabilidades:**
- Mantener sistema prompt con definiciones de tools
- Analizar respuesta de Ollama
- Decidir si ejecutar una tool
- Formatear resultados para mostrar

**Flujo de decisión:**
1. Usuario escribe: "¿Cuánto es 5 + 3?"
2. Agente prepara prompt:
   ```
   [SYSTEM PROMPT con descripción de tools]
   [USER INPUT: "¿Cuánto es 5 + 3?"]
   ```
3. Ollama analiza y responde:
   ```json
   {
       "action": "calculator",
       "input": {"expression": "5 + 3"}
   }
   ```
4. Agente ejecuta calculator("5 + 3")
5. Resultado: `{"status": "success", "result": 8}`
6. Formatea: "✅ Resultado: 5 + 3 = 8"
7. Muestra en consola

---

### 4. **CONFIG** - Configuración Centralizada

```
config/
├── settings.py (Settings class)
│   ├── OLLAMA_MODEL
│   ├── OLLAMA_BASE_URL
│   ├── OLLAMA_TEMPERATURE
│   ├── OLLAMA_TOP_K
│   ├── OLLAMA_TOP_P
│   ├── REQUEST_TIMEOUT
│   └── print_config()
│
└── __init__.py
```

**Responsabilidades:**
- Cargar variables de .env
- Proporcionar configuración a todo el proyecto
- Centralizar cambios

---

## Flujo de Prompts

### System Prompt (Construcción Dinámica)

```
You are a helpful assistant with access to the following tools:

Tool: search_internet
Description: Busca información en internet usando DuckDuckGo...
Parameters: {"query": "string", "max_results": "int"}
Example prompts that trigger this tool: 
  - Busca información sobre Python
  - ¿Cuál es la capital de Francia?

Tool: calculator
Description: Realiza cálculos matemáticos...
Parameters: {"expression": "string"}
Example prompts that trigger this tool:
  - ¿Cuánto es 5 más 3?
  - Multiplica 7 por 8

When the user asks you a question, follow these steps:
1. Analyze the user's request
2. Decide which tool is most appropriate
3. If you decide to use a tool, respond ONLY with:
   {"action": "tool_name", "input": {...}}
4. If no tool is needed, respond naturally
```

### User Input → LLM Response

```
USER: "Busca Python"
↓
[Ollama analiza]
↓
LLM RESPONSE: {"action": "search_internet", "input": {"query": "Python"}}
↓
Agent ejecuta: search_internet(query="Python")
↓
Resultado: {
  "status": "success",
  "results": [
    {
      "title": "Python Programming Language",
      "body": "Python is a programming language...",
      "href": "https://python.org"
    },
    ...
  ]
}
↓
Mostrado como:
📚 Resultados para 'Python':
1. Python Programming Language
   Python is a programming language...
   🔗 https://python.org
```

---

## Adición de una Nueva Tool - Paso a Paso

### Paso 1: Crear tool en `tools/nueva_tool.py`

```python
def mi_herramienta(param1: str) -> dict:
    """Descripción breve"""
    try:
        resultado = hacer_algo(param1)
        return {
            "status": "success",
            "result": resultado
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e)
        }

MI_HERRAMIENTA_DEFINITION = {
    "name": "mi_herramienta",
    "description": "Descripción que ayude al LLM a decidir usarla",
    "parameters": {
        "param1": "string - descripción"
    },
    "example_prompts": [
        "Ejemplo de pregunta que triggee esta tool"
    ]
}
```

### Paso 2: Importar en `tools/__init__.py`

```python
from .nueva_tool import mi_herramienta

__all__ = ['search_internet', 'calculator', 'mi_herramienta']
```

### Paso 3: Agregar al agente en `agents/main_agent.py`

```python
# En imports:
from tools import search_internet, calculator, mi_herramienta
from tools.nueva_tool import MI_HERRAMIENTA_DEFINITION

# En __init__:
self.tools = {
    "search_internet": search_internet,
    "calculator": calculator,
    "mi_herramienta": mi_herramienta
}

self.tool_definitions = {
    "search_internet": SEARCH_TOOL_DEFINITION,
    "calculator": CALCULATOR_TOOL_DEFINITION,
    "mi_herramienta": MI_HERRAMIENTA_DEFINITION
}

# En _execute_tool():
elif tool_name == "mi_herramienta":
    result = tool_function(
        param1=tool_input.get("param1", "")
    )
```

---

## Flujo de Ejecución Completo

```python
# 1. Usuario ejecuta main.py
# ↓
# 2. Se crea Agent instance
agent = Agent(model="mistral:latest")

# 3. Se carga system prompt con todas las tools
agent._build_system_prompt()

# 4. User escribe en consola
user_input = "¿Cuánto es 10 * 5?"

# 5. Agent procesa
messages = [
    {"role": "system", "content": "[SYSTEM PROMPT CON TOOLS]"},
    {"role": "user", "content": "¿Cuánto es 10 * 5?"}
]

# 6. Envía a Ollama (LLM)
response = llm.chat(messages)
# → response = '{"action": "calculator", "input": {"expression": "10 * 5"}}'

# 7. Parse JSON
action_data = json.loads(response)
# → action_data = {"action": "calculator", "input": {"expression": "10 * 5"}}

# 8. Execute Tool
result = calculator(expression="10 * 5")
# → result = {"status": "success", "result": 50}

# 9. Format
formatted = "✅ Resultado: 10 * 5 = 50"

# 10. Display
print(f"🤖 Agente: {formatted}")
```

---

## Diseño de Patrones

### 1. **Separación de Responsabilidades**
- `tools/` - Qué hacer (lógica)
- `agents/` - Cuándo hacerlo (decisión)
- `utils/` - Cómo conectar (infraestructura)
- `config/` - Dónde hacerlo (configuración)

### 2. **Composición sobre Herencia**
```python
# En lugar de heredar, componemos:
class Agent:
    def __init__(self):
        self.llm = OllamaClient()  # composición
        self.tools = {...}  # diccionario de tools
```

### 3. **Metadata Pattern**
Cada tool define metadatos para que el LLM entienda:
```python
TOOL_DEFINITION = {
    "name": "...",
    "description": "...",  # Crucial para que el LLM entienda
    "parameters": {...},
    "example_prompts": [...]
}
```

### 4. **JSON Communication**
LLM y Agent se comunican por JSON estructurado:
```json
{"action": "tool_name", "input": {...}}
```

---

## Puntos de Extensión

### Fácil de Extender:
✅ Agregar nuevas tools (solo copiar patrón)
✅ Cambiar modelo (editar .env)
✅ Cambiar parámetros LLM (config/settings.py)

### Más Complejo:
⚠️ Cambiar formato de comunicación LLM-Agent
⚠️ Soportar múltiples agentes en paralelo
⚠️ Agregar memory/contexto persistente

---

## Tecnologías Utilizadas

| Componente | Tecnología | Propósito |
|-----------|-----------|----------|
| LLM Local | Ollama | Ejecutar modelos abiertos |
| Búsqueda | DuckDuckGo | API de búsqueda gratuita |
| HTTP | requests | Comunicarse con Ollama |
| Config | python-dotenv | Variables de entorno |
| Python | 3.8+ | Lenguaje base |

---

## Performance y Optimización

### Timeouts
- Ollama: 30 segundos por request
- Búsqueda: Hereda timeout de Ollama

### Limitaciones Actuales
- Búsqueda limitada a 5 resultados
- Calculadora sin soporte para funciones avanzadas
- No hay caché de resultados
- No hay logging persistente

### Mejoras Posibles
- Agregar caché con Redis
- Implementar rate limiting
- Agregar logging estructurado
- Soportar múltiples modelos en paralelo

---

## Diagrama de Clases

```
┌──────────────────────┐
│    OllamaClient      │
├──────────────────────┤
│ - model: str         │
│ - base_url: str      │
│ - temperature: float │
├──────────────────────┤
│ + generate(prompt)   │
│ + chat(messages)     │
└──────────────────────┘
         △
         │ usa
         │
┌──────────────────────┐
│      Agent           │
├──────────────────────┤
│ - llm: OllamaClient  │
│ - tools: dict        │
│ - tool_defs: dict    │
├──────────────────────┤
│ + process_input()    │
│ + _execute_tool()    │
│ + _format_result()   │
│ + chat()             │
└──────────────────────┘
         △
         │ contiene
         │
    ┌────┴─────────────────────────┐
    │                              │
┌───────────────┐      ┌──────────────────┐
│search_internet│      │   calculator     │
├───────────────┤      ├──────────────────┤
│+ search()     │      │+ calculate()     │
└───────────────┘      └──────────────────┘
```

---

**Actualizado**: 2026-07-13  
**Versión**: 1.0 (Educativa)
