import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Configuración del proyecto desde variables de entorno"""

    # Proveedor de LLM: 'ollama' (local) o 'claude' (nube)
    LLM_PROVIDER = os.getenv('LLM_PROVIDER', 'ollama').strip().lower()

    # Ollama
    OLLAMA_MODEL = os.getenv('OLLAMA_MODEL', 'llama3.2:latest')
    OLLAMA_BASE_URL = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
    OLLAMA_TEMPERATURE = float(os.getenv('OLLAMA_TEMPERATURE', '0.7'))
    OLLAMA_TOP_K = int(os.getenv('OLLAMA_TOP_K', '40'))
    OLLAMA_TOP_P = float(os.getenv('OLLAMA_TOP_P', '0.9'))

    # Claude (Anthropic). .strip() evita fallos por espacios accidentales.
    ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY', '').strip()
    CLAUDE_MODEL = os.getenv('CLAUDE_MODEL', 'claude-opus-4-8').strip()
    CLAUDE_MAX_TOKENS = int(os.getenv('CLAUDE_MAX_TOKENS', '1024'))

    # Timeout para requests (segundos).
    # Los modelos locales pueden tardar en la PRIMERA petición porque Ollama
    # los carga en memoria (cold start). 120s da margen para modelos grandes.
    REQUEST_TIMEOUT = 120

    # Modo debug: si está activo, el agente imprime el resultado CRUDO de cada
    # tool (lo que realmente recibió el modelo), para distinguir entre lo que
    # vino de la herramienta y lo que el modelo pudo agregar de su memoria.
    DEBUG = os.getenv('DEBUG', 'false').lower() in ('true', '1', 'yes', 'si', 'sí')

    @classmethod
    def print_config(cls):
        """Muestra la configuración actual"""
        print(f"\n{'='*50}")
        print(f"Configuración del Proyecto")
        print(f"{'='*50}")
        print(f"Proveedor: {cls.LLM_PROVIDER}")
        if cls.LLM_PROVIDER == 'claude':
            print(f"Modelo Claude: {cls.CLAUDE_MODEL}")
            key_ok = "configurada" if cls.ANTHROPIC_API_KEY else "FALTANTE"
            print(f"API Key: {key_ok}")
        else:
            print(f"Modelo Ollama: {cls.OLLAMA_MODEL}")
            print(f"URL Ollama: {cls.OLLAMA_BASE_URL}")
        print(f"{'='*50}\n")
