@echo off
REM Script para ejecutar el agente en Windows

echo Activando virtual environment...
call venv\Scripts\activate.bat

echo.
echo Ejecutando agente...
python main.py

pause
