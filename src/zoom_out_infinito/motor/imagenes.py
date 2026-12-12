"""Carga de fotos: orientación EXIF, recorte al formato del video y pirámide de resoluciones."""

from __future__ import annotations

from collections import OrderedDict
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageOps

TAMANO_MINIMO_PIRAMIDE = 16


def cargar_foto(ruta: Path, ancho: int, alto: int, max_ancho: int) -> np.ndarray:
    """Carga la foto recortada (tipo "cover") a la proporción ancho:alto, en BGR.

    El resultado mide como mucho `max_ancho` de ancho; nunca se agranda por encima
    de la resolución original.
    """
    lado = int(max(max_ancho, max_ancho * alto / ancho))
    with Image.open(ruta) as im:
        im.draft("RGB", (lado, lado))  # decodifica JPEG grandes a menor escala, más rápido
        im = ImageOps.exif_transpose(im).convert("RGB")

    iw, ih = im.size
    proporcion = ancho / alto
    if iw / ih > proporcion:
        nuevo_w = round(ih * proporcion)
        izq = (iw - nuevo_w) // 2
        im = im.crop((izq, 0, izq + nuevo_w, ih))
    else:
        nuevo_h = round(iw / proporcion)
        arriba = (ih - nuevo_h) // 2
        im = im.crop((0, arriba, iw, arriba + nuevo_h))

    destino_w = min(im.width, max_ancho)
    destino_h = max(1, round(destino_w * alto / ancho))
    if (destino_w, destino_h) != im.size:
        im = im.resize((destino_w, destino_h), Image.Resampling.LANCZOS, reducing_gap=3.0)

    return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)


def crear_piramide(imagen: np.ndarray) -> list[np.ndarray]:
    """Versiones a la mitad de tamaño sucesivamente, para dibujar recuadros chicos sin aliasing."""
    niveles = [imagen]
    while min(niveles[-1].shape[:2]) >= 2 * TAMANO_MINIMO_PIRAMIDE:
        h, w = niveles[-1].shape[:2]
        niveles.append(cv2.resize(niveles[-1], (w // 2, h // 2), interpolation=cv2.INTER_AREA))
    return niveles


class CacheFotos:
    """Mantiene en memoria solo las pirámides de las fotos usadas recientemente."""

    def __init__(
        self, rutas: list[Path], ancho: int, alto: int, max_ancho: int, capacidad: int = 10
    ) -> None:
        self._rutas = rutas
        self._ancho = ancho
        self._alto = alto
        self._max_ancho = max_ancho
        self._capacidad = capacidad
        self._cache: OrderedDict[int, list[np.ndarray]] = OrderedDict()

    def piramide(self, indice: int) -> list[np.ndarray]:
        if indice in self._cache:
            self._cache.move_to_end(indice)
            return self._cache[indice]
        foto = cargar_foto(self._rutas[indice], self._ancho, self._alto, self._max_ancho)
        piramide = crear_piramide(foto)
        self._cache[indice] = piramide
        if len(self._cache) > self._capacidad:
            self._cache.popitem(last=False)
        return piramide
