"""
Genera el banner de portada (PNG) del repositorio.
Ejecuta:  python assets/generar_banner.py
Requiere: Pillow  (pip install pillow)
"""

import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 400
AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "banner.png")

# --- Colores (estilo GitHub dark + acento azul) ---
BG_TOP = (13, 17, 23)      # #0d1117
BG_BOT = (26, 22, 46)      # tinte violeta sutil
ACENTO = (88, 166, 255)    # #58a6ff
BLANCO = (240, 246, 252)
GRIS = (139, 148, 158)
GRIS_TENUE = (110, 118, 129)
CHIP_BG = (28, 33, 48)
CHIP_TXT = (201, 209, 217)

FUENTES = r"C:\Windows\Fonts"


def cargar(nombres, tamano):
    for n in nombres:
        ruta = os.path.join(FUENTES, n)
        if os.path.exists(ruta):
            return ImageFont.truetype(ruta, tamano)
    return ImageFont.load_default()


titulo_f = cargar(["segoeuib.ttf", "arialbd.ttf"], 74)
sub_f = cargar(["segoeui.ttf", "arial.ttf"], 30)
chip_f = cargar(["segoeui.ttf", "arial.ttf"], 24)
pie_f = cargar(["segoeui.ttf", "arial.ttf"], 23)

# --- Lienzo con degradado vertical ---
img = Image.new("RGB", (W, H), BG_TOP)
draw = ImageDraw.Draw(img)
for y in range(H):
    t = y / H
    color = tuple(int(BG_TOP[i] + (BG_BOT[i] - BG_TOP[i]) * t) for i in range(3))
    draw.line([(0, y), (W, y)], fill=color)

# Barra de acento a la izquierda
draw.rectangle([0, 0, 10, H], fill=ACENTO)

MARGEN = 72

# Título y subtítulo
draw.text((MARGEN, 78), "Agente con Tools", font=titulo_f, fill=BLANCO)
draw.text((MARGEN, 178),
          "Tool-calling nativo  ·  Multi-proveedor  ·  Patrón Reflection",
          font=sub_f, fill=GRIS)

# Chips de las 4 herramientas
chips = ["search_internet", "calculator", "converter", "redactora_emails"]
x, y = MARGEN, 248
for c in chips:
    izq, arr, der, aba = draw.textbbox((0, 0), c, font=chip_f)
    tw, th = der - izq, aba - arr
    px, py = 18, 11
    w, h = tw + px * 2, th + py * 2
    draw.rounded_rectangle([x, y, x + w, y + h], radius=h // 2,
                           fill=CHIP_BG, outline=ACENTO, width=2)
    draw.text((x + px - izq, y + py - arr), c, font=chip_f, fill=CHIP_TXT)
    x += w + 16

# Pie
draw.text((MARGEN, 342),
          "Proyecto educativo  ·  Ollama (local)  +  Claude (nube)  ·  Python",
          font=pie_f, fill=GRIS_TENUE)

img.save(SALIDA)
print(f"Banner generado en: {SALIDA}")
