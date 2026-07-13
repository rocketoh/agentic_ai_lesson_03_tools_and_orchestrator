from typing import Optional, List
import anthropic
from config import Settings


class ClaudeClient:
    """
    Cliente para Claude (Anthropic) con la MISMA interfaz que OllamaClient.

    Traduce entre el formato NEUTRAL que usa el agente y el formato de la
    API de Anthropic, de modo que el agente no necesita saber qué proveedor
    está usando.

    Formato neutral de mensajes (lo que maneja el agente):
      - {"role": "system", "content": str}
      - {"role": "user", "content": str}
      - {"role": "assistant", "content": str, "tool_calls": [
            {"id": str, "name": str, "arguments": dict}
        ]}
      - {"role": "tool", "tool_call_id": str, "name": str, "content": str}
    """

    def __init__(self, model: Optional[str] = None, api_key: Optional[str] = None):
        self.model = model or Settings.CLAUDE_MODEL
        self.max_tokens = Settings.CLAUDE_MAX_TOKENS
        self.api_key = api_key or Settings.ANTHROPIC_API_KEY

        if not self.api_key:
            raise ValueError(
                "Falta ANTHROPIC_API_KEY. Configúrala en el archivo .env"
            )

        self.client = anthropic.Anthropic(api_key=self.api_key)

    def chat(self, messages: list, tools: Optional[list] = None) -> dict:
        """
        Envía la conversación a Claude y devuelve el mensaje del asistente
        en formato NEUTRAL (con 'content' y/o 'tool_calls').
        """
        try:
            system_prompt, anthropic_messages = self._to_anthropic_messages(messages)
            anthropic_tools = self._to_anthropic_tools(tools) if tools else None

            kwargs = {
                "model": self.model,
                "max_tokens": self.max_tokens,
                "messages": anthropic_messages,
            }
            if system_prompt:
                kwargs["system"] = system_prompt
            if anthropic_tools:
                kwargs["tools"] = anthropic_tools
                # Desactivar el paralelismo: forzamos MÁXIMO una tool por turno.
                # Sin esto, el modelo puede pedir search + converter a la vez, y
                # el converter recibiría un valor inventado (el resultado de la
                # búsqueda aún no existe). Así el encadenamiento es secuencial:
                # search (turno 1) -> ver resultado -> converter (turno 2).
                kwargs["tool_choice"] = {
                    "type": "auto",
                    "disable_parallel_tool_use": True,
                }

            response = self.client.messages.create(**kwargs)

            return self._from_anthropic_response(response)

        except anthropic.AuthenticationError:
            return {"role": "assistant", "content": "ERROR: API key de Anthropic inválida"}
        except anthropic.APIConnectionError:
            return {"role": "assistant", "content": "ERROR: No hay conexión con la API de Anthropic"}
        except Exception as e:
            return {"role": "assistant", "content": f"ERROR: {str(e)}"}

    # ------------------------------------------------------------------
    # Traducción NEUTRAL -> Anthropic
    # ------------------------------------------------------------------
    def _to_anthropic_messages(self, messages: list):
        """
        Convierte el historial neutral al formato de Anthropic.
        - Los mensajes 'system' se extraen a un string aparte (Anthropic los
          recibe en el parámetro 'system', no dentro de 'messages').
        - Los resultados de tools consecutivos se agrupan en un solo mensaje
          'user' (Anthropic espera todos los tool_result juntos).
        """
        system_parts = []
        result = []

        for msg in messages:
            role = msg.get("role")

            if role == "system":
                system_parts.append(msg.get("content", ""))

            elif role == "user":
                result.append({"role": "user", "content": msg.get("content", "")})

            elif role == "assistant":
                blocks = []
                content = (msg.get("content") or "").strip()
                if content:
                    blocks.append({"type": "text", "text": content})
                for call in msg.get("tool_calls", []) or []:
                    blocks.append({
                        "type": "tool_use",
                        "id": call["id"],
                        "name": call["name"],
                        "input": call.get("arguments", {}) or {},
                    })
                if blocks:
                    result.append({"role": "assistant", "content": blocks})

            elif role == "tool":
                tool_result_block = {
                    "type": "tool_result",
                    "tool_use_id": msg.get("tool_call_id", ""),
                    "content": msg.get("content", ""),
                }
                # Agrupar con el mensaje user anterior si también son tool_result
                if (result and result[-1]["role"] == "user"
                        and isinstance(result[-1]["content"], list)):
                    result[-1]["content"].append(tool_result_block)
                else:
                    result.append({"role": "user", "content": [tool_result_block]})

        system_prompt = "\n\n".join(p for p in system_parts if p)
        return system_prompt, result

    def _to_anthropic_tools(self, tools: list) -> list:
        """
        Convierte los esquemas de tools del formato OpenAI/Ollama
        ({"type": "function", "function": {...}}) al formato de Anthropic
        ({"name", "description", "input_schema"}).
        """
        anthropic_tools = []
        for tool in tools:
            fn = tool.get("function", tool)
            anthropic_tools.append({
                "name": fn["name"],
                "description": fn.get("description", ""),
                "input_schema": fn.get("parameters", {"type": "object", "properties": {}}),
            })
        return anthropic_tools

    # ------------------------------------------------------------------
    # Traducción Anthropic -> NEUTRAL
    # ------------------------------------------------------------------
    def _from_anthropic_response(self, response) -> dict:
        """Convierte la respuesta de Anthropic al mensaje neutral del asistente."""
        text_parts = []
        tool_calls = []

        for block in response.content:
            if block.type == "text":
                text_parts.append(block.text)
            elif block.type == "tool_use":
                tool_calls.append({
                    "id": block.id,
                    "name": block.name,
                    "arguments": block.input or {},
                })

        message = {"role": "assistant", "content": "".join(text_parts).strip()}
        if tool_calls:
            message["tool_calls"] = tool_calls
        return message
