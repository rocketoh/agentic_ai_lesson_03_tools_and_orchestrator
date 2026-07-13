import json
import requests
from typing import Optional
from config import Settings


class OllamaClient:
    """Cliente para interactuar con modelos Ollama locales"""

    def __init__(self, model: Optional[str] = None, base_url: Optional[str] = None):
        """
        Inicializa el cliente de Ollama

        Args:
            model: Nombre del modelo (ej: 'mistral:latest')
            base_url: URL base de Ollama
        """
        self.model = model or Settings.OLLAMA_MODEL
        self.base_url = base_url or Settings.OLLAMA_BASE_URL
        self.temperature = Settings.OLLAMA_TEMPERATURE
        self.top_k = Settings.OLLAMA_TOP_K
        self.top_p = Settings.OLLAMA_TOP_P

    def generate(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        Genera texto usando el modelo configurado

        Args:
            prompt: Prompt del usuario
            system_prompt: Prompt del sistema (contexto)

        Returns:
            Respuesta generada por el modelo
        """
        try:
            url = f"{self.base_url}/api/generate"

            full_prompt = prompt
            if system_prompt:
                full_prompt = f"{system_prompt}\n\n{prompt}"

            payload = {
                "model": self.model,
                "prompt": full_prompt,
                "temperature": self.temperature,
                "top_k": self.top_k,
                "top_p": self.top_p,
                "stream": False,
            }

            response = requests.post(
                url,
                json=payload,
                timeout=Settings.REQUEST_TIMEOUT
            )
            response.raise_for_status()

            result = response.json()
            return result.get("response", "").strip()

        except requests.exceptions.ConnectionError:
            return f"ERROR: No puedo conectar a Ollama en {self.base_url}. ¿Está corriendo?"
        except requests.exceptions.Timeout:
            return "ERROR: Timeout al conectar con Ollama"
        except Exception as e:
            return f"ERROR: {str(e)}"

    def chat(self, messages: list, tools: Optional[list] = None) -> dict:
        """
        Chat con el modelo usando el formato NEUTRAL (el mismo que ClaudeClient).

        Si se pasan `tools`, el modelo puede pedir usarlas (tool-calling
        nativo): en ese caso la respuesta incluirá 'tool_calls'.

        Args:
            messages: Historial en formato neutral (ver ClaudeClient)
            tools: Esquemas de tools en formato OpenAI/Ollama (opcional)

        Returns:
            Mensaje del asistente en formato neutral:
            {"role": "assistant", "content": str, "tool_calls": [
                {"id": str, "name": str, "arguments": dict}
            ]}
        """
        try:
            url = f"{self.base_url}/api/chat"

            payload = {
                "model": self.model,
                "messages": self._to_ollama_messages(messages),
                "stream": False,
                # En Ollama los parámetros de muestreo van dentro de "options"
                "options": {
                    "temperature": self.temperature,
                    "top_k": self.top_k,
                    "top_p": self.top_p,
                },
            }

            # Solo agregamos 'tools' si nos las pasan (ya vienen en formato Ollama)
            if tools:
                payload["tools"] = tools

            response = requests.post(
                url,
                json=payload,
                timeout=Settings.REQUEST_TIMEOUT
            )
            response.raise_for_status()

            result = response.json()
            return self._from_ollama_message(result.get("message", {}))

        except requests.exceptions.ConnectionError:
            return {"role": "assistant", "content": f"ERROR: No puedo conectar a Ollama en {self.base_url}. ¿Está corriendo?"}
        except requests.exceptions.Timeout:
            return {"role": "assistant", "content": "ERROR: Timeout al conectar con Ollama"}
        except Exception as e:
            return {"role": "assistant", "content": f"ERROR: {str(e)}"}

    def _to_ollama_messages(self, messages: list) -> list:
        """Traduce el historial neutral al formato que espera la API de Ollama."""
        result = []
        for msg in messages:
            role = msg.get("role")

            if role in ("system", "user"):
                result.append({"role": role, "content": msg.get("content", "")})

            elif role == "assistant":
                ollama_msg = {"role": "assistant", "content": msg.get("content", "") or ""}
                tool_calls = msg.get("tool_calls") or []
                if tool_calls:
                    ollama_msg["tool_calls"] = [
                        {"function": {"name": c["name"], "arguments": c.get("arguments", {}) or {}}}
                        for c in tool_calls
                    ]
                result.append(ollama_msg)

            elif role == "tool":
                # Ollama identifica el resultado por orden/nombre, no por id
                result.append({"role": "tool", "content": msg.get("content", "")})

        return result

    def _from_ollama_message(self, message: dict) -> dict:
        """Normaliza el mensaje de Ollama al formato neutral con ids sintéticos."""
        normalized = {"role": "assistant", "content": (message.get("content") or "").strip()}

        tool_calls = message.get("tool_calls") or []
        if tool_calls:
            normalized["tool_calls"] = [
                {
                    "id": f"call_{i}",
                    "name": tc.get("function", {}).get("name", ""),
                    "arguments": tc.get("function", {}).get("arguments", {}) or {},
                }
                for i, tc in enumerate(tool_calls)
            ]
        return normalized
