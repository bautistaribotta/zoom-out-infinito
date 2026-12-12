"""Texto superpuesto fijo (no hace zoom), dibujado con la tipografía Geist."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .config import ConfigTexto, PosicionTexto

FUENTE = Path(__file__).resolve().parents[1] / "recursos" / "fuentes" / "Geist-Variable.ttf"
INTERLINEADO = 0.12  # relativo al tamaño de letra
MARGEN_VERTICAL = 0.12  # relativo al alto del video, para arriba/abajo


class CapaTexto:
    """Capa RGBA prerenderizada que se mezcla sobre cada cuadro."""

    def __init__(self, bgr: np.ndarray, alfa: np.ndarray, x: int, y: int) -> None:
        self._bgr = bgr.astype(np.float32)
        self._alfa = alfa.astype(np.float32)[..., None] / 255.0
        self._x, self._y = x, y

    @classmethod
    def crear(cls, cfg: ConfigTexto, ancho: int, alto: int) -> CapaTexto | None:
        contenido = cfg.contenido.strip("\n")
        if not contenido.strip():
            return None

        tamano = max(8, round(cfg.tamano * min(ancho, alto)))
        fuente = ImageFont.truetype(str(FUENTE), tamano)
        fuente.set_variation_by_axes([min(900, max(100, cfg.peso))])

        capa = Image.new("RGBA", (ancho, alto), (0, 0, 0, 0))
        dibujo = ImageDraw.Draw(capa)
        espaciado = round(tamano * INTERLINEADO)
        caja = dibujo.multiline_textbbox(
            (0, 0), contenido, font=fuente, spacing=espaciado, align="center"
        )
        alto_texto = caja[3] - caja[1]
        if cfg.posicion == PosicionTexto.ARRIBA:
            y = alto * MARGEN_VERTICAL
        elif cfg.posicion == PosicionTexto.ABAJO:
            y = alto * (1 - MARGEN_VERTICAL) - alto_texto
        else:
            y = (alto - alto_texto) / 2
        origen = (ancho / 2, y - caja[1])
        argumentos = dict(font=fuente, spacing=espaciado, align="center", anchor="ma")

        if cfg.sombra:
            sombra = Image.new("RGBA", (ancho, alto), (0, 0, 0, 0))
            desplazamiento = max(1, tamano // 30)
            ImageDraw.Draw(sombra).multiline_text(
                (origen[0], origen[1] + desplazamiento), contenido, fill=(0, 0, 0, 150),
                **argumentos,
            )
            capa = Image.alpha_composite(
                capa, sombra.filter(ImageFilter.GaussianBlur(max(1, tamano // 12)))
            )
            dibujo = ImageDraw.Draw(capa)

        dibujo.multiline_text(origen, contenido, fill=(*cfg.color, 255), **argumentos)

        rgba = np.asarray(capa)
        filas = np.flatnonzero(rgba[..., 3].any(axis=1))
        columnas = np.flatnonzero(rgba[..., 3].any(axis=0))
        if not filas.size:
            return None
        y0, y1 = filas[0], filas[-1] + 1
        x0, x1 = columnas[0], columnas[-1] + 1
        recorte = rgba[y0:y1, x0:x1]
        return cls(recorte[..., 2::-1], recorte[..., 3], int(x0), int(y0))

    def aplicar(self, lienzo: np.ndarray) -> None:
        h, w = self._alfa.shape[:2]
        roi = lienzo[self._y : self._y + h, self._x : self._x + w]
        roi[:] = (roi * (1 - self._alfa) + self._bgr * self._alfa + 0.5).astype(np.uint8)
