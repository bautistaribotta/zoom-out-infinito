"""Genera el ícono de la app a partir del ícono "video" de Lucide (https://lucide.dev/icons/video).

    .venv\\Scripts\\python.exe empaquetado\\generar_icono.py

Dibuja el trazo del SVG original (grilla de 24, trazo de 2, puntas y uniones redondeadas)
en blanco sobre un cuadrado redondeado oscuro, con supermuestreo para bordes suaves, y
guarda un .ico multi-tamaño y un PNG de 1024 px.
"""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))
from zoom_out_infinito.motor.colores import oklch_a_rgb  # noqa: E402

FONDO = oklch_a_rgb("oklch(0.205 0 0)")  # --card del tema oscuro de shadcn
TRAZO = oklch_a_rgb("oklch(0.985 0 0)")  # --foreground
LADO = 2048  # se dibuja grande y se reduce
RADIO_FONDO = 0.225  # esquinas del cuadrado, relativo al lado
ESCALA_ICONO = 0.62  # cuánto del lado ocupa la grilla de 24 de Lucide
TAMANOS_ICO = [16, 20, 24, 32, 40, 48, 64, 96, 128, 256]

# Ícono "video" de Lucide 1.90:
#   <path d="m16 13 5.223 3.482a.5.5 0 0 0 .777-.416V7.87a.5.5 0 0 0-.752-.432L16 10.5" />
#   <rect x="2" y="6" width="14" height="12" rx="2" />
# Los arcos de radio 0.5 quedan cubiertos por las uniones redondeadas del trazo de 2.
CAMARA = [(16, 13), (21.223, 16.482), (21.75, 16.4), (22, 16.066), (22, 7.87),
          (21.75, 7.48), (21.248, 7.438), (16, 10.5)]
RECTANGULO = (2, 6, 16, 18)
RADIO_RECTANGULO = 2
GROSOR = 2


def dibujar(lado: int) -> Image.Image:
    im = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, lado - 1, lado - 1), radius=round(lado * RADIO_FONDO), fill=FONDO)

    k = lado * ESCALA_ICONO / 24
    centro = (12, 12)

    def p(x: float, y: float) -> tuple[float, float]:
        return lado / 2 + (x - centro[0]) * k, lado / 2 + (y - centro[1]) * k

    grosor = GROSOR * k
    x0, y0, x1, y1 = RECTANGULO
    # El trazo del SVG va centrado sobre el contorno: medio grosor afuera y medio adentro
    afuera = (*p(x0 - GROSOR / 2, y0 - GROSOR / 2), *p(x1 + GROSOR / 2, y1 + GROSOR / 2))
    d.rounded_rectangle(afuera, radius=(RADIO_RECTANGULO + GROSOR / 2) * k, outline=TRAZO,
                        width=round(grosor))

    puntos = [p(x, y) for x, y in CAMARA]
    d.line(puntos, fill=TRAZO, width=round(grosor), joint="curve")
    r = grosor / 2
    for x, y in (puntos[0], puntos[-1]):  # puntas redondeadas
        d.ellipse((x - r, y - r, x + r, y + r), fill=TRAZO)
    return im


def main() -> None:
    grande = dibujar(LADO)
    destino = RAIZ / "src" / "zoom_out_infinito" / "recursos"
    png = grande.resize((1024, 1024), Image.Resampling.LANCZOS)
    png.save(destino / "icono.png")
    imagenes = [grande.resize((t, t), Image.Resampling.LANCZOS) for t in TAMANOS_ICO]
    imagenes[-1].save(destino / "icono.ico", sizes=[(t, t) for t in TAMANOS_ICO],
                      append_images=imagenes[:-1])
    print("Generados:", destino / "icono.ico", destino / "icono.png")


if __name__ == "__main__":
    main()
