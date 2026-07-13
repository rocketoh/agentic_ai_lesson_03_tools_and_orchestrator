# ⚡ Inicio Rápido

## 1️⃣ Verificar que Ollama está corriendo

```bash
ollama serve
```

(Debe mostrar algo como: `Listening on [::]:11434`)

## 2️⃣ Activar el entorno virtual

**Windows (cmd):**
```cmd
venv\Scripts\activate.bat
```

**Windows (PowerShell):**
```powershell
venv\Scripts\Activate.ps1
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

O simplemente ejecutar el script:
- **Windows:** `run.bat`
- **Linux/Mac:** `bash run.sh`

## 3️⃣ Ejecutar el agente

```bash
python main.py
```

## 4️⃣ Probar el agente

```
👤 Tú: ¿Cuánto es 5 más 3?
🤖 Agente: ✅ Resultado: 5 + 3 = 8

👤 Tú: Busca información sobre Python
🤖 Agente: 📚 Resultados para 'Python'...

👤 Tú: salir
👋 ¡Hasta luego!
```

## 5️⃣ Cambiar de modelo

Edita `.env`:
```env
OLLAMA_MODEL=phi:latest
# O:
OLLAMA_MODEL=llama3:latest
```

---

## 📚 Documentación

- **README.md** - Guía completa
- **ARQUITECTURA.md** - Diseño técnico detallado
- **EJEMPLOS.md** - Ejemplos y cómo agregar tools

---

## 🔧 Troubleshooting Rápido

| Problema | Solución |
|----------|----------|
| "No puedo conectar a Ollama" | Verifica que `ollama serve` está ejecutándose |
| "Modelo no encontrado" | Descarga: `ollama pull mistral` |
| "ModuleNotFoundError" | Activa venv: `venv\Scripts\activate` |
| Búsqueda no funciona | Verifica conexión a internet |

---

**¡Listo! Ahora estás preparado para explorar el proyecto.** 🚀
