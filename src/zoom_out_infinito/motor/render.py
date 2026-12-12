"""Composición de cada cuadro del zoom out infinito.

Geometría: cada foto ocupa un cuadro lógico de ancho x alto. La foto i está dentro de la
foto i + 1, achicada por `s` (escala_recuadro) y con su esquina en `posiciones[i]`.

Durante la transición i la cámara vive en coordenadas de la foto i + 1 y pasa de mostrar
solo el recuadro de la foto i (tamaño s) a mostrar la foto i + 1 completa (tamaño 1).
El tamaño de la cámara crece de forma exponencial (s ** (1 - u)), así la velocidad del
zoom se percibe constante, y escala alrededor del punto fijo F de la semejanza
"foto completa -> recuadro", así el recuadro se aleja en línea recta sin desvíos.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import cv2
import numpy as np

from .config import Configuracion, Suavizado
from .imagenes import CacheFotos
from .posiciones import generar_posiciones
from .texto import CapaTexto

ANCHO_MINIMO_VISIBLE = 1.0  # px; los recuadros más chicos no se dibujan


@dataclass(frozen=True)
class Momento:
    transicion: int  # índice i: la foto i se está convirtiendo en recuadro de la i + 1
    progreso: float  # 0..1 dentro de la transición


class LineaDeTiempo:
    """Convierte segundos en (transición, progreso)."""

    def __init__(self, cfg: Configuracion) -> None:
        self.n = len(cfg.fotos)
        self.pausa_inicial = cfg.pausa_inicial
        self.transicion = cfg.duracion_transicion
        self.pausa_por_foto = cfg.pausa_por_foto
        self.pausa_final = cfg.pausa_final
        transiciones = max(0, self.n - 1)
        self.duracion = (
            cfg.pausa_inicial
            + transiciones * cfg.duracion_transicion
            + max(0, transiciones - 1) * cfg.pausa_por_foto
            + cfg.pausa_final
        )

    def momento(self, t: float) -> Momento:
        if self.n < 2:
            return Momento(0, 0.0)
        t -= self.pausa_inicial
        if t <= 0:
            return Momento(0, 0.0)
        tramo = self.transicion + self.pausa_por_foto
        for i in range(self.n - 1):
            inicio = i * tramo
            if t < inicio + self.transicion:
                return Momento(i, max(0.0, (t - inicio) / self.transicion))
            if i < self.n - 2 and t < inicio + tramo:
                return Momento(i, 1.0)  # pausa sobre la foto i + 1
        return Momento(self.n - 2, 1.0)


# Curva de velocidad ajustada al video de ejemplo: casi se detiene cuando una foto llena
# la pantalla (10 % de la velocidad media) y en la mitad de la transición va al 190 %.
FRENADA = 0.9


def _suave(u: float) -> float:
    """Progreso con velocidad proporcional a 1 - FRENADA * cos(2πu)."""
    return u - FRENADA / (2 * math.pi) * math.sin(2 * math.pi * u)


def _cobertura(inicio: float, fin: float, n: int) -> np.ndarray:
    """Fracción de cada píxel 0..n-1 cubierta por el intervalo [inicio, fin)."""
    idx = np.arange(n, dtype=np.float32)
    return np.clip(np.minimum(idx + 1, fin) - np.maximum(idx, inicio), 0.0, 1.0)


def _mezclar(lienzo: np.ndarray, parche: np.ndarray, mascara: np.ndarray) -> None:
    m = mascara[..., None]
    lienzo[:] = (lienzo * (1 - m) + parche * m + 0.5).astype(np.uint8)


def pegar(
    lienzo: np.ndarray,
    x0: float,
    y0: float,
    ancho: float,
    alto: float,
    imagen: np.ndarray | None = None,
    color: tuple[int, int, int] | None = None,
) -> None:
    """Dibuja una imagen (o un rectángulo de color BGR) en coordenadas de pantalla con
    precisión subpíxel. Los bordes se suavizan según la fracción de cada píxel cubierta."""
    alto_l, ancho_l = lienzo.shape[:2]
    rx0, ry0 = max(0, math.floor(x0)), max(0, math.floor(y0))
    rx1, ry1 = min(ancho_l, math.ceil(x0 + ancho)), min(alto_l, math.ceil(y0 + alto))
    if rx1 <= rx0 or ry1 <= ry0:
        return
    w, h = rx1 - rx0, ry1 - ry0

    if imagen is not None:
        kx, ky = ancho / imagen.shape[1], alto / imagen.shape[0]
        # Los centros de píxel de OpenCV están en coordenadas enteras: de ahí el 0.5 * k - 0.5
        matriz = np.array(
            [[kx, 0, x0 - rx0 + 0.5 * kx - 0.5], [0, ky, y0 - ry0 + 0.5 * ky - 0.5]],
            dtype=np.float64,
        )
        parche = cv2.warpAffine(
            imagen, matriz, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE
        )
    else:
        parche = np.empty((h, w, 3), dtype=np.uint8)
        parche[:] = color

    cx = _cobertura(x0 - rx0, x0 + ancho - rx0, w)
    cy = _cobertura(y0 - ry0, y0 + alto - ry0, h)
    roi = lienzo[ry0:ry1, rx0:rx1]

    # El interior se copia directo; solo los bordes de 1 px se mezclan.
    llenas_x = np.flatnonzero(cx >= 1.0)
    llenas_y = np.flatnonzero(cy >= 1.0)
    if llenas_x.size and llenas_y.size:
        ix0, ix1 = llenas_x[0], llenas_x[-1] + 1
        iy0, iy1 = llenas_y[0], llenas_y[-1] + 1
    else:
        ix0 = ix1 = iy0 = iy1 = 0
    roi[iy0:iy1, ix0:ix1] = parche[iy0:iy1, ix0:ix1]

    for ys, xs in (
        (slice(0, iy0), slice(None)),
        (slice(iy1, None), slice(None)),
        (slice(iy0, iy1), slice(0, ix0)),
        (slice(iy0, iy1), slice(ix1, None)),
    ):
        sub = roi[ys, xs]
        if sub.size:
            _mezclar(sub, parche[ys, xs], np.outer(cy[ys], cx[xs]))


class Renderizador:
    def __init__(self, cfg: Configuracion, cache: CacheFotos | None = None) -> None:
        cfg.validar()
        self.cfg = cfg
        self.ancho, self.alto = cfg.ancho, cfg.alto
        self.n = len(cfg.fotos)
        self.s = cfg.escala_recuadro
        self.linea = LineaDeTiempo(cfg)
        self.posiciones = generar_posiciones(
            self.n - 1, cfg.escala_recuadro, cfg.margen, cfg.semilla
        )
        self._fotos = cache if cache is not None else CacheFotos()
        self._max_ancho = math.ceil(cfg.ancho * cfg.calidad_fuente)
        self._color_borde = tuple(reversed(cfg.color_borde))  # RGB -> BGR
        self._texto = CapaTexto.crear(cfg.texto, cfg.ancho, cfg.alto)
        self._ultimo: tuple[float, np.ndarray] | None = None

    @property
    def duracion(self) -> float:
        return self.linea.duracion

    @property
    def total_cuadros(self) -> int:
        return max(1, round(self.duracion * self.cfg.fps))

    def cuadro(self, indice: int) -> np.ndarray:
        return self.cuadro_en(indice / self.cfg.fps)

    def tiempo_animado(self, t: float) -> float:
        """Con el efecto cuadro a cuadro, la animación solo avanza a saltos: el tiempo se
        redondea hacia abajo al último paso, así se repite el mismo cuadro hasta el siguiente."""
        pasos = self.cfg.pasos_por_segundo
        if not pasos:
            return t
        return math.floor(t * pasos + 1e-6) / pasos

    def cuadro_en(self, t: float) -> np.ndarray:
        t = self.tiempo_animado(t)
        if self._ultimo is not None and self._ultimo[0] == t:
            return self._ultimo[1].copy()
        lienzo = self._componer_en(t)
        self._ultimo = (t, lienzo)
        return lienzo.copy()

    def _componer_en(self, t: float) -> np.ndarray:
        m = self.linea.momento(t)
        u = _suave(m.progreso) if self.cfg.suavizado == Suavizado.SUAVE else m.progreso
        lienzo = self.componer(m.transicion, u)
        if self._texto is not None:
            self._texto.aplicar(lienzo)
        return lienzo

    def camara(self, i: int, u: float) -> tuple[float, float, float]:
        """Esquina (x, y) y escala de pantalla de la foto i + 1 en el progreso u."""
        W, H, s = self.ancho, self.alto, self.s
        px, py = self.posiciones[i]
        fx, fy = px * W / (1 - s), py * H / (1 - s)  # punto fijo
        k = s ** (1 - u)  # tamaño de la cámara relativo a la foto i + 1
        escala = 1 / k
        return -fx * (1 - k) * escala, -fy * (1 - k) * escala, escala

    def componer(self, i: int, u: float) -> np.ndarray:
        W, H = self.ancho, self.alto
        lienzo = np.zeros((H, W, 3), dtype=np.uint8)

        if self.n == 1:
            self._dibujar_foto(lienzo, 0, 0.0, 0.0, 1.0)
            return lienzo

        x0, y0, escala = self.camara(i, u)
        nivel = i + 1
        self._dibujar_foto(lienzo, nivel, x0, y0, escala)

        while nivel > 0:
            px, py = self.posiciones[nivel - 1]
            x0 += px * W * escala
            y0 += py * H * escala
            escala *= self.s
            nivel -= 1
            if W * escala < ANCHO_MINIMO_VISIBLE:
                break
            if self.cfg.borde > 0:
                b = self.cfg.borde * W * escala
                pegar(lienzo, x0 - b, y0 - b, W * escala + 2 * b, H * escala + 2 * b,
                      color=self._color_borde)
            self._dibujar_foto(lienzo, nivel, x0, y0, escala)

        return lienzo

    def _dibujar_foto(
        self, lienzo: np.ndarray, indice: int, x0: float, y0: float, escala: float
    ) -> None:
        ancho, alto = self.ancho * escala, self.alto * escala
        if x0 >= self.ancho or y0 >= self.alto or x0 + ancho <= 0 or y0 + alto <= 0:
            return
        piramide = self._fotos.piramide(
            self.cfg.fotos[indice], self.ancho, self.alto, self._max_ancho
        )
        # El nivel más chico que todavía no haya que agrandar
        imagen = piramide[0]
        for nivel in piramide:
            if nivel.shape[1] >= ancho:
                imagen = nivel
            else:
                break
        pegar(lienzo, x0, y0, ancho, alto, imagen=imagen)
