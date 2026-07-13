#!/bin/bash
# Script para ejecutar el agente en Linux/Mac

echo "Activando virtual environment..."
source venv/bin/activate

echo ""
echo "Ejecutando agente..."
python main.py
