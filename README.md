![Agente con Tools](assets/banner.png)

# 🤖 Agente con Tools - Proyecto Educativo

Un proyecto educativo que demuestra cómo crear un agente de IA que puede usar diferentes herramientas para resolver tareas.

## 📚 Características

- **Agente Inteligente**: Usa modelos Ollama para decidir qué herramienta usar
- **Búsqueda en Internet**: Busca información usando DuckDuckGo
- **Calculadora**: Realiza operaciones matemáticas
- **Extensible**: Fácil agregar nuevas tools
- **Interfaz por Consola**: Chat interactivo

## 🏗️ Estructura del Proyecto

```
agentic_ai_lesson_03/
├── main.py                 # Punto de entrada (interfaz por consola)
├── requirements.txt        # Dependencias del proyecto
├── .env                    # Configuración (variables de entorno)
├── .gitignore             # Archivos a ignorar en git
│
├── config/
│   ├── __init__.py
│   └── settings.py        # Configuración centralizada
│
├── utils/
│   ├── __init__.py
│   └── llm.py            # Cliente Ollama
│
├── tools/
│   ├── __init__.py
│   ├── search_internet.py # Tool de búsqueda
│   └── calculator.py      # Tool de calculadora
│
├── agents/
│   ├── __init__.py
│   └── main_agent.py     # Agente principal (lógica de decisión)
│
└── data/                  # Datos (si los necesitas)
```

## 🚀 Instalación y Configuración

### 1. Crear el entorno virtual

```bash
python -m venv venv
```

**En Windows:**
```bash
venv\Scripts\activate
```

**En Linux/Mac:**
```bash
source venv/bin/activate
```

### 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 3. Configurar Ollama

Asegúrate de tener Ollama corriendo:

```bash
ollama serve
```

(En otra terminal/ventana)

### 4. Configurar .env

Edita el archivo `.env` y selecciona el modelo que quieres usar:

```env
OLLAMA_MODEL=mistral:latest
```

**Opciones disponibles:**
- `phi:latest`
- `mistral:latest` (recomendado)
- `llama3:latest`
- `llama3.2:latest`

## 💻 Uso

```bash
python main.py
```

### Ejemplos de uso:

```
👤 Tú: ¿Cuánto es 5 más 3?
🤖 Agente: ✅ Resultado: 5 + 3 = 8

👤 Tú: Busca información sobre Python
🤖 Agente: 📚 Resultados para 'Python'...
          [muestra resultados de búsqueda]

👤 Tú: Multiplica 7 por 8
🤖 Agente: ✅ Resultado: 7 * 8 = 56

👤 Tú: ¿Cuál es la capital de Francia?
🤖 Agente: [busca en internet y retorna resultados]
```

## 🔧 Cómo Funciona

### 1. **Input del Usuario**
El usuario escribe una pregunta o comando en la consola.

### 2. **Decisión del Agente**
El agente (usando el modelo Ollama) analiza la pregunta y decide:
- ¿Necesito usar la herramienta de búsqueda?
- ¿Necesito usar la calculadora?
- ¿Puedo responder directamente?

### 3. **Ejecución de la Tool**
Si el agente decide usar una herramienta, la ejecuta con los parámetros apropiados.

### 4. **Formateo y Presentación**
El resultado se formatea de manera legible para el usuario.

## 📖 Cómo Agregar una Nueva Tool

### Paso 1: Crear la tool en `tools/`

```python
# tools/mi_nueva_tool.py

def mi_nueva_tool(parametro1: str) -> dict:
    """Descripción de lo que hace"""
    # Implementar lógica
    return {
        "status": "success",
        "result": "resultado"
    }

MI_NUEVA_TOOL_DEFINITION = {
    "name": "mi_nueva_tool",
    "description": "Descripción que ayude al agente a decidir usarla",
    "parameters": {
        "parametro1": "string - descripción"
    },
    "example_prompts": [
        "Ejemplo de prompt que debería triggear esta tool"
    ]
}
```

### Paso 2: Importar en `tools/__init__.py`

```python
from .mi_nueva_tool import mi_nueva_tool

__all__ = ['search_internet', 'calculator', 'mi_nueva_tool']
```

### Paso 3: Agregar al Agente en `agents/main_agent.py`

Agregar al diccionario `self.tools` e `self.tool_definitions`:

```python
from tools import search_internet, calculator, mi_nueva_tool
from tools.mi_nueva_tool import MI_NUEVA_TOOL_DEFINITION

# En __init__:
self.tools = {
    "search_internet": search_internet,
    "calculator": calculator,
    "mi_nueva_tool": mi_nueva_tool  # Agregar aquí
}

self.tool_definitions = {
    "search_internet": SEARCH_TOOL_DEFINITION,
    "calculator": CALCULATOR_TOOL_DEFINITION,
    "mi_nueva_tool": MI_NUEVA_TOOL_DEFINITION  # Agregar aquí
}
```

### Paso 4: Manejar en `_execute_tool()`

Agregar el caso en el método `_execute_tool()`:

```python
elif tool_name == "mi_nueva_tool":
    result = tool_function(
        parametro1=tool_input.get("parametro1", "")
    )
```

## 🎓 Conceptos Educativos

Este proyecto demuestra:

- **Agent Design Pattern**: Cómo un agente decide qué herramienta usar
- **Tool Use**: Implementación de herramientas que el agente puede invocar
- **LLM Integration**: Integración con modelos de lenguaje locales (Ollama)
- **JSON Communication**: Cómo el agente comunica sus decisiones en JSON
- **Error Handling**: Manejo de errores en tools y API calls
- **Project Structure**: Organización profesional de código Python

## 🔐 Seguridad

- Las tools están diseñadas para ser seguras
- La calculadora valida expresiones para evitar inyecciones
- La búsqueda usa una API oficial de DuckDuckGo
- Los parámetros se validan antes de ejecutar

## 🛠️ Troubleshooting

### Error: "No puedo conectar a Ollama"
- Verifica que Ollama está corriendo: `ollama serve`
- Verifica que `OLLAMA_BASE_URL` en `.env` es correcto

### Error: "Modelo no encontrado"
- Lista los modelos disponibles: `ollama list`
- Descarga el modelo: `ollama pull mistral`
- Actualiza `OLLAMA_MODEL` en `.env`

### La búsqueda no funciona
- Verifica conexión a internet
- Verifica que `duckduckgo-search` está instalado: `pip install duckduckgo-search`

## 📝 Variables de Entorno

```env
OLLAMA_MODEL=mistral:latest          # Modelo a usar
OLLAMA_BASE_URL=http://localhost:11434  # URL de Ollama
OLLAMA_TEMPERATURE=0.7               # Creatividad (0.0-1.0)
OLLAMA_TOP_K=40                     # Top K sampling
OLLAMA_TOP_P=0.9                    # Top P sampling
```

## 📚 Recursos Útiles

- [Ollama](https://ollama.ai/) - Ejecutar LLMs localmente
- [DuckDuckGo Search](https://duckduckgo.com/) - API de búsqueda
- [OpenAI Tool Use](https://platform.openai.com/docs/guides/function-calling) - Patrón de tool use
- [Anthropic Tool Use](https://docs.anthropic.com/tool-use) - Documentación oficial de tool use

## 🗺️ Cómo Opera Este Proyecto (Diagramas)

### 1) Vista general — de la consola al modelo y las tools

```
┌──────────────┐
│   Usuario    │  escribe en la consola
│  (main.py)   │
└──────┬───────┘
       │
       ▼
┌─────────────────────────────────────────────────────────────┐
│                    AGENTE  (agents/main_agent.py)            │
│                    Bucle ReAct + tool-calling nativo         │
└───────┬─────────────────────────────────────────┬───────────┘
        │                                          │
        │ get_llm_client()                         │ tools/  (el modelo
        │ elige el PROVEEDOR según .env            │ decide cuál usar)
        ▼                                          ▼
┌───────────────────────────┐         ┌───────────────────────────┐
│   PROVEEDOR (el cerebro)  │         │   HERRAMIENTAS             │
│                           │         │                           │
│  LLM_PROVIDER=ollama      │         │  🔍 search_internet       │
│    OllamaClient           │         │      (Wikipedia)          │
│    → local, tu PC         │         │  🧮 calculator            │
│    → llama3.2 / mistral   │         │  📏 converter             │
│                           │         │  ✍️  redactora_emails      │
│  LLM_PROVIDER=claude      │         │      (patrón Reflection)  │
│    ClaudeClient           │         │                           │
│    → nube, Anthropic      │         └───────────────────────────┘
│    → haiku / sonnet / opus│
└───────────────────────────┘
```

> **Proveedor** = quién ejecuta el modelo y por qué vía te conectas (Ollama en
> tu PC, o Anthropic en la nube). **Modelo** = el cerebro que razona. Cada
> proveedor tiene su propio catálogo de modelos.

### 2) El bucle ReAct (razonar → actuar → observar)

```
Usuario: "busca la altura del Everest y conviértela a km"
   │
   ▼
╔══════════════════════════════════════════════════════════╗
║  BUCLE ReAct  (máximo 5 pasos)                           ║
║                                                          ║
║   Paso 1  El modelo decide qué tool usar                 ║
║           └─ GUARD: solo 1 tool por turno (secuencial)   ║
║   Paso 2  Ejecuta la tool  →  observa el resultado REAL  ║
║   Paso 3  ¿Necesita otra tool? ──sí──> vuelve al Paso 1  ║
║           ¿Ya tiene todo?      ──no──> respuesta final   ║
╚══════════════════════════════════════════════════════════╝

Ejemplo real (cadena de 2 tools):
   Paso 1 → search_internet("Everest")  → "8848,86 metros"
   Paso 2 → converter(8848.86, m, km)   → 8.85 km   (usa el dato REAL)
   Paso 3 → respuesta final: "8,85 km"
```

### 3) Arquitectura híbrida — orquestación + Reflection

Cuando se pide redactar un correo, **dos proveedores cooperan a la vez**:
Claude orquesta y evalúa; Llama (open source) redacta.

```
Claude (ORQUESTADOR)  ── llama a redactora_emails ──┐
                                                     ▼
        ┌──────────────  PATRÓN REFLECTION  ──────────────┐
        │                                                 │
        │   ✍️  PASO 1: Llama REDACTA el borrador          │
        │                    │                            │
        │                    ▼                            │
        │   📊 Claude EVALÚA con rúbrica de 5 elementos    │
        │      (claridad, tono, estructura,               │
        │       completitud, concisión)  →  puntaje       │
        │                    │                            │
        │        ¿puntaje ≥ umbral (4.8)?                 │
        │         │no                    │sí              │
        │         ▼                      ▼                │
        │   🔁 PASO 2: Llama MEJORA    ✅ correo final      │
        │      con el feedback                            │
        │         │                                       │
        │         ▼                                       │
        │   📊 Claude re-evalúa  →  se queda con el MEJOR   │
        │      (ej: 3.82 → 4.60)                           │
        └─────────────────────────────────────────────────┘
                                                     │
Claude (ORQUESTADOR)  ◀── recibe el correo final ────┘
```

> **Cada modelo hace lo que mejor sabe:** Llama genera texto (gratis, local),
> Claude juzga con criterio y coordina. Eso es la arquitectura híbrida real:
> no un proveedor, sino varios cooperando.

### 4) La capa de traducción (por qué funciona con ambos)

```
        AGENTE  (habla un solo "idioma neutral")
           │
     get_llm_client(proveedor)
        ┌──┴───────────┐
        ▼              ▼
  OllamaClient    ClaudeClient
   traduce a       traduce a
   /api/chat       Messages API (Anthropic)
   (formato        (system aparte,
    Ollama)         tool_use / tool_result)
```

El agente no sabe con quién habla; cada cliente traduce el formato neutral al
de su proveedor. Agregar OpenAI o Gemini sería solo crear un cliente más.

## 📄 Licencia

Este proyecto es de código abierto y está disponible bajo la licencia MIT.

---

**Autor**: Proyecto Educativo
**Última actualización**: 2026-07-13
