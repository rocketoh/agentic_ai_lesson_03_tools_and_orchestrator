#!/usr/bin/env python3
"""
Proyecto: Agente con Tools
Descripción: Un agente de IA que puede usar diferentes herramientas para responder preguntas
             Soporta búsqueda en internet y cálculos matemáticos
"""

import sys
from config import Settings
from agents import Agent


def print_welcome():
    """Muestra el mensaje de bienvenida"""
    Settings.print_config()
    print("🤖 Bienvenido al Agente con Tools")
    print("="*50)
    print("\nTienes acceso a estas herramientas:")
    print("  🔍 Búsqueda en Internet")
    print("  🧮 Calculadora (suma, resta, multiplicación, división)")
    print("  📏 Convertidor de Unidades (Fahrenheit a Celsius, Celsius a Fahrenheit, Km a metros, etc)")
    print("\nEscribe 'salir' o 'exit' para terminar")
    print("="*50 + "\n")


def main():
    """Función principal del programa"""
    print_welcome()

    # Inicializar el agente
    agent = Agent()

    # Loop de conversación
    while True:
        try:
            user_input = input("\n👤 Tú: ").strip()

            # Salir si el usuario lo pide
            if user_input.lower() in ['salir', 'exit', 'quit']:
                print("\n👋 ¡Hasta luego!")
                break

            if not user_input:
                continue

            # Procesar input
            response = agent.chat(user_input)

            print(f"\n🤖 Agente: {response}")

        except KeyboardInterrupt:
            print("\n\n👋 ¡Hasta luego!")
            break
        except Exception as e:
            print(f"\n❌ Error: {str(e)}")


if __name__ == "__main__":
    main()
