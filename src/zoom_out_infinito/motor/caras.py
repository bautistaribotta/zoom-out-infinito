"""Detección de caras con YuNet (incluido en OpenCV), para que los recuadros no las tapen.

Las caras se devuelven como rectángulos normalizados (x0, y0, x1, y1) en 0..1, primero
respecto de la foto completa y después, con `en_recorte`, respecto del recorte al formato
del video que hace `cargar_foto`.
"""

from __future__ import annotations

import threading
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageOps

MODELO = Path(__file__).resolve().parents[1] / "recursos" / "modelos" / "face_detection_yunet_2023mar.onnx"
LADO_DETECCION = 960  # px del lado largo; alcanza para caras chicas en fotos grupales
UMBRAL = 0.7  # confianza mínima (el valor por defecto de YuNet, 0.9, se pierde caras de perfil)

# Margen alrededor de la cara detectada, en fracción de su ancho / alto: YuNet marca de
# las cejas al mentón, y también conviene no tapar el pelo.
MARGEN_LADOS = 0.25
MARGEN_ARRIBA = 0.6
MARGEN_ABAJO = 0.15

Rect = tuple[float, float, float, float]


@dataclass(frozen=True)
class CarasFoto:
    ancho: int  # tamaño de la foto ya orientada según EXIF
    alto: int
    caras: tuple[Rect, ...]  # normalizadas a la foto completa, con margen

    def en_recorte(self, ancho_video: int, alto_video: int) -> list[Rect]:
        """Pasa las caras al recorte centrado a la proporción del video (ver `cargar_foto`)."""
        w, h = self.ancho, self.alto
        resultado = []
        for x0, y0, x1, y1 in self.caras:
            if w / h > ancho_video / alto_video:  # más ancha: se recorta a los costados
                cw = h * ancho_video / alto_video
                izq = (w - cw) / 2
                x0, x1 = (x0 * w - izq) / cw, (x1 * w - izq) / cw
            else:  # más alta: se recorta arriba y abajo
                ch = w * alto_video / ancho_video
                arriba = (h - ch) / 2
                y0, y1 = (y0 * h - arriba) / ch, (y1 * h - arriba) / ch
            r = (max(0.0, x0), max(0.0, y0), min(1.0, x1), min(1.0, y1))
            if r[2] > r[0] and r[3] > r[1]:
                resultado.append(r)
        return resultado


class DetectorCaras:
    """Detector compartido con caché por archivo. Se puede usar desde varios hilos."""

    def __init__(self, modelo: Path = MODELO) -> None:
        self._modelo = modelo
        self._detector: cv2.FaceDetectorYN | None = None
        self._lock = threading.Lock()
        self._cache: dict[tuple[str, int], CarasFoto] = {}

    def caras(self, ruta: Path) -> CarasFoto:
        ruta = Path(ruta)
        clave = (str(ruta.resolve()), ruta.stat().st_mtime_ns)
        with self._lock:
            if clave in self._cache:
                return self._cache[clave]

        with Image.open(ruta) as im:
            im.draft("RGB", (LADO_DETECCION, LADO_DETECCION))
            im = ImageOps.exif_transpose(im).convert("RGB")
            # Tamaño real (draft puede haber reducido la decodificación): se usan proporciones
            ancho, alto = im.size
            im.thumbnail((LADO_DETECCION, LADO_DETECCION), Image.Resampling.BILINEAR)
        imagen = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)

        with self._lock:
            caras = self._detectar(imagen)
            resultado = CarasFoto(ancho, alto, caras)
            self._cache[clave] = resultado
        return resultado

    def _detectar(self, imagen: np.ndarray) -> tuple[Rect, ...]:
        h, w = imagen.shape[:2]
        if self._detector is None:
            self._detector = cv2.FaceDetectorYN.create(str(self._modelo), "", (w, h), UMBRAL)
        self._detector.setInputSize((w, h))
        _, filas = self._detector.detect(imagen)
        if filas is None:
            return ()
        caras = []
        for fila in filas:
            x, y, cw, ch = (float(v) for v in fila[:4])
            x0 = (x - cw * MARGEN_LADOS) / w
            x1 = (x + cw * (1 + MARGEN_LADOS)) / w
            y0 = (y - ch * MARGEN_ARRIBA) / h
            y1 = (y + ch * (1 + MARGEN_ABAJO)) / h
            caras.append((max(0.0, x0), max(0.0, y0), min(1.0, x1), min(1.0, y1)))
        return tuple(caras)


_detector_global: DetectorCaras | None = None
_lock_global = threading.Lock()


def detector() -> DetectorCaras:
    global _detector_global
    with _lock_global:
        if _detector_global is None:
            _detector_global = DetectorCaras()
        return _detector_global
