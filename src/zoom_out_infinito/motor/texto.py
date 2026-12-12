"""Texto superpuesto fijo (no hace zoom): una parte pegada a la izquierda y otra a la
derecha, sobre la misma línea, dejando libre el centro del cuadro."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .config import ConfigTexto, Fuente, PosicionTexto

CARPETA_FUENTES = Path(__file__).resolve().parents[1] / "recursos" / "fuentes"
ARCHIVOS = {
    Fuente.INTER: CARPETA_FUENTES / "InterVariable.woff2",
    Fuente.GEIST: CARPETA_FUENTES / "Geist-Variable.ttf",
}
TAMANO_OPTICO_INTER = 24  # variante entre texto y display; iguala el ancho de SF Pro


def _cargar_fuente(cfg: ConfigTexto, tamano: int) -> ImageFont.FreeTypeFont:
    fuente = ImageFont.truetype(str(ARCHIVOS[cfg.fuente]), tamano)
    peso = min(900, max(100, cfg.peso))
    ejes = [e["name"] for e in fuente.get_variation_axes()]
    valores = [TAMANO_OPTICO_INTER if nombre == b"Optical size" else peso for nombre in ejes]
    fuente.set_variation_by_axes(valores)
    return fuente


class CapaTexto:
    """Capa RGBA prerenderizada que se mezcla sobre cada cuadro."""

    def __init__(self, bgr: np.ndarray, alfa: np.ndarray, x: int, y: int) -> None:
        self._bgr = bgr.astype(np.float32)
        self._alfa = alfa.astype(np.float32)[..., None] / 255.0
        self._x, self._y = x, y

    @classmethod
    def crear(cls, cfg: ConfigTexto, ancho: int, alto: int) -> CapaTexto | None:
        izquierda, derecha = cfg.izquierda.strip(), cfg.derecha.strip()
        if not izquierda and not derecha:
            return None

        lado = min(ancho, alto)
        fuente = _cargar_fuente(cfg, max(8, round(cfg.tamano * lado)))
        margen = cfg.margen * lado
        alto_mayuscula = -fuente.getbbox("H", anchor="ls")[1]

        if cfg.posicion == PosicionTexto.ARRIBA:
            base = margen + alto_mayuscula
        elif cfg.posicion == PosicionTexto.ABAJO:
            base = alto - margen
        else:  # centrado vertical sobre la altura de las mayúsculas
            base = (alto + alto_mayuscula) / 2

        textos = [(izquierda, (margen, base), "ls"), (derecha, (ancho - margen, base), "rs")]
        capa = Image.new("RGBA", (ancho, alto), (0, 0, 0, 0))

        if cfg.sombra:
            sombra = Image.new("RGBA", (ancho, alto), (0, 0, 0, 0))
            dibujo_sombra = ImageDraw.Draw(sombra)
            desplazamiento = max(1, round(alto_mayuscula / 20))
            for texto, (x, y), ancla in textos:
                if texto:
                    dibujo_sombra.text((x, y + desplazamiento), texto, font=fuente,
                                       fill=(0, 0, 0, 140), anchor=ancla)
            radio = max(1, round(alto_mayuscula / 8))
            capa = Image.alpha_composite(capa, sombra.filter(ImageFilter.GaussianBlur(radio)))

        dibujo = ImageDraw.Draw(capa)
        for texto, posicion, ancla in textos:
            if texto:
                dibujo.text(posicion, texto, font=fuente, fill=(*cfg.color, 255), anchor=ancla)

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
