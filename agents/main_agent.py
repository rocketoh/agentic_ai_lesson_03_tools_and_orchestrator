import json
from typing import Optional, Dict, Any, List
from config import Settings
from utils import get_llm_client
from utils.llm import OllamaClient
from tools import search_internet, calculator, converter
from tools.search_internet import SEARCH_TOOL_DEFINITION, detect_language
from tools.calculator import CALCULATOR_TOOL_DEFINITION
from tools.converter import CONVERTER_TOOL_DEFINITION
from tools.redactora_emails import redactora_emails, REDACTORA_TOOL_DEFINITION


# El prompt del sistema ya NO describe las tools: ahora las tools se pasan
# como esquema estructurado (tool-calling nativo). Aquí fijamos el
# comportamiento, el idioma y —clave para el Escalón 2— la instrucción de
# resolver PASO A PASO (encadenar herramientas cuando haga falta).
SYSTEM_PROMPT = (
    "Eres un asistente útil que resuelve tareas PASO A PASO.\n"
    "Tienes herramientas para buscar información, calcular y convertir "
    "unidades. Reglas:\n"
    "- Usa las herramientas para obtener datos reales; nunca los inventes.\n"
    "- Llama SOLO UNA herramienta por turno. Espera a ver su resultado real "
    "antes de llamar la siguiente. NUNCA uses variables ni referencias como "
    "'$(...)' como argumento: usa siempre el valor concreto que devolvió la "
    "herramienta anterior.\n"
    "- Si una tarea necesita varios pasos, hazlos UNO A UNO: llama una "
    "herramienta, observa su resultado y solo entonces decide el siguiente "
    "paso. Por ejemplo, si te piden buscar una cantidad y convertirla, "
    "primero búscala y, con ese dato, llama a la herramienta de conversión.\n"
    "- No des la respuesta final hasta tener TODOS los datos necesarios.\n"
    "- Para CUALQUIER conversión de unidades usa SIEMPRE la herramienta "
    "'converter'. Nunca calcules conversiones de memoria, aunque parezcan "
    "simples (por ejemplo metros a kilómetros).\n"
    "- Para redactar o escribir un CORREO o EMAIL usa SIEMPRE la herramienta "
    "'redactora_emails'. Nunca escribas el correo tú directamente.\n"
    "- Responde en el mismo idioma del usuario, de forma breve y clara."
)

# Tope de seguridad: cuántas rondas de tool-calling permitimos antes de cortar.
# Evita bucles infinitos si el modelo insiste en llamar tools sin terminar.
MAX_TOOL_ROUNDS = 5


class Agent:
    """
    Agente con tool-calling NATIVO.

    A diferencia de la versión anterior (que parseaba un JSON a mano), aquí:
    1. Enviamos al modelo los ESQUEMAS de las tools.
    2. El modelo decide y devuelve llamadas estructuradas ('tool_calls').
    3. Ejecutamos las tools y le devolvemos los resultados al modelo.
    4. El modelo redacta la respuesta final en lenguaje natural.
    """

    def __init__(self, provider: Optional[str] = None):
        """
        Inicializa el agente con el proveedor de LLM configurado.

        Args:
            provider: 'ollama' o 'claude'. Si es None, usa el valor de .env
                      (Settings.LLM_PROVIDER). Ambos proveedores usan
                      tool-calling nativo tras la misma interfaz.
        """
        self.llm = get_llm_client(provider)

        # Mapa nombre -> función Python que ejecuta la tool
        self.tools = {
            "search_internet": search_internet,
            "calculator": calculator,
            "converter": converter,
            "redactora_emails": redactora_emails,
        }

        # Esquemas que se envían al modelo (formato estándar de tool-calling)
        self.tools_schema: List[dict] = [
            SEARCH_TOOL_DEFINITION,
            CALCULATOR_TOOL_DEFINITION,
            CONVERTER_TOOL_DEFINITION,
            REDACTORA_TOOL_DEFINITION,
        ]

    def chat(self, user_input: str) -> str:
        """
        Interfaz pública para interactuar con el agente.

        Args:
            user_input: Input del usuario

        Returns:
            Respuesta final del agente
        """
        if not user_input.strip():
            return "Por favor, ingresa una pregunta o comando."
        return self._run(user_input)

    def _run(self, user_input: str) -> str:
        """
        Ejecuta el bucle ReAct: el modelo razona, actúa (llama tools), observa
        el resultado y decide el siguiente paso, hasta dar una respuesta final
        (sin más tools) o agotar MAX_TOOL_ROUNDS.

        Imprime cada paso para que se vea EXACTAMENTE qué hace el agente. La
        decisión de encadenar tools la toma el modelo, no código fijo.
        """
        messages: List[dict] = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_input},
        ]

        print("\n" + "=" * 60)
        print(f"🧠 Tarea: {user_input}")
        print("=" * 60)

        for step in range(1, MAX_TOOL_ROUNDS + 1):
            print(f"\n── Paso {step} " + "─" * 44)
            print("[🤖 El agente le pregunta al modelo qué hacer...]")

            message = self.llm.chat(messages, tools=self.tools_schema)

            thinking = (message.get("content") or "").strip()
            tool_calls = message.get("tool_calls")

            # GUARD DE SECUENCIALIDAD (funciona para cualquier proveedor).
            # Si el modelo pide varias tools en el mismo turno, nos quedamos
            # SOLO con la primera. Así una tool que depende del resultado de
            # otra no puede ejecutarse con un valor inventado: forzamos que el
            # modelo vea el resultado real antes de decidir la siguiente.
            # (En Claude además lo evitamos en la API con disable_parallel;
            #  esto cubre a Ollama, que no tiene ese parámetro.)
            if tool_calls and len(tool_calls) > 1:
                print(f"[⚠️  El modelo pidió {len(tool_calls)} tools a la vez; "
                      f"ejecuto solo la primera para mantener el orden]")
                tool_calls = [tool_calls[0]]
                message["tool_calls"] = tool_calls

            # Guardamos la respuesta del modelo en el historial
            messages.append(message)

            # Si el modelo NO pidió tools, ya terminó: es la respuesta final
            if not tool_calls:
                print("[✅ El modelo ya no necesita herramientas: respuesta final]")
                return thinking if thinking else "(sin respuesta)"

            # Algunos modelos "piensan en voz alta" junto con la llamada a tool
            if thinking:
                print(f"[💭 El modelo razona]: {thinking}")

            # El modelo decidió actuar: ejecutamos la tool que pidió
            print(f"[🧩 El modelo decidió usar {len(tool_calls)} herramienta(s)]")
            for call in tool_calls:
                name = call.get("name", "")
                args = call.get("arguments", {}) or {}
                call_id = call.get("id", "")

                result = self._execute_tool(name, args, user_input)

                # Devolvemos el resultado al modelo para que decida el paso
                # siguiente (usar otra tool) o redactar la respuesta final.
                # tool_call_id y name son necesarios para el formato de Claude.
                messages.append({
                    "role": "tool",
                    "tool_call_id": call_id,
                    "name": name,
                    "content": json.dumps(result, ensure_ascii=False),
                })

        print("\n[⛔ Se alcanzó el máximo de pasos permitidos]")
        return "No pude completar la tarea (demasiados pasos de herramientas)."

    def _execute_tool(self, name: str, args: Dict[str, Any], user_input: str) -> dict:
        """
        Ejecuta la tool solicitada por el modelo con los argumentos dados.

        Args:
            name: Nombre de la tool (ej: 'calculator')
            args: Argumentos que propuso el modelo (ej: {'expression': '5+3'})
            user_input: Texto original del usuario (para detectar el idioma
                        en la búsqueda, ya que el query viene recortado)

        Returns:
            Diccionario con el resultado de la tool
        """
        if name not in self.tools:
            return {"status": "error", "error": f"La tool '{name}' no existe"}

        print(f"[🔧 Acción: ejecutar '{name}' con argumentos {args}]")
        tool_function = self.tools[name]

        try:
            if name == "search_internet":
                # El idioma se detecta del texto ORIGINAL del usuario,
                # no del query recortado que propone el modelo.
                language = detect_language(user_input) if user_input else None
                result = tool_function(
                    query=args.get("query", ""),
                    max_results=3,
                    language=language,
                )
            elif name == "calculator":
                result = tool_function(expression=args.get("expression", ""))
            elif name == "converter":
                result = tool_function(
                    value=args.get("value", 0),
                    from_unit=args.get("from_unit", ""),
                    to_unit=args.get("to_unit", ""),
                )
            elif name == "redactora_emails":
                # PATRÓN HÍBRIDO ORQUESTADOR/OBRERO:
                #   - Llama (open source) REDACTA el correo (tarea de texto).
                #   - Claude EVALÚA con criterio (patrón Reflection).
                # El agente que orquesta es Claude; aquí delega la redacción al
                # modelo local y se reserva el juicio para el modelo capaz.
                print("[🧩 Delegando: Llama redacta | Claude evalúa (Reflection)]")
                result = tool_function(
                    descripcion=args.get("descripcion", ""),
                    redactor=OllamaClient(),             # obrero: modelo open source
                    evaluador=get_llm_client("claude"),  # evaluador: modelo capaz
                )
            else:
                result = {"status": "error", "error": "Tool no manejada"}

        except Exception as e:
            result = {"status": "error", "error": str(e)}

        # Observación breve (siempre visible): permite seguir la cadena de
        # pasos sin ahogarse en JSON. Es el resultado REAL, solo truncado.
        observacion = json.dumps(result, ensure_ascii=False)
        if len(observacion) > 220:
            observacion = observacion[:220] + " ...(truncado)"
        print(f"[👁️ Observación (lo que devolvió la tool): {observacion}]")

        # Modo debug: resultado CRUDO completo que se le devuelve al modelo.
        # Sirve para comparar con la respuesta final y saber qué vino de la
        # tool y qué pudo agregar el modelo por su cuenta.
        if Settings.DEBUG:
            print("[🐛 DEBUG] Resultado completo que recibió el modelo:")
            print(json.dumps(result, ensure_ascii=False, indent=2))

        return result
