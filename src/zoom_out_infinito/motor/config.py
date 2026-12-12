"""Configuración de un render.

Los valores por defecto reproducen el video de ejemplo "my 2026 in pictures":
recuadros del 29 % sin marco pegados a los bordes, ~1,1 s por foto, frenada al
completar cada foto, animación cuadro a cuadro a 9,2 pasos por segundo y texto
chico a los costados.
"""

from __future__ import annotations

import dataclasses
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path

RGB = tuple[int, int, int]


class Suavizado(str, Enum):
    CONTINUO = "continuo"  # velocidad de zoom constante durante todo el video
    SUAVE = "suave"  # frena cuando cada foto llena la pantalla y acelera en el medio


class PosicionTexto(str, Enum):
    ARRIBA = "arriba"
    CENTRO = "centro"
    ABAJO = "abajo"


class Fuente(str, Enum):
    INTER = "inter"  # la más parecida a SF Pro, la del video de ejemplo
    GEIST = "geist"


@dataclass
class ConfigTexto:
    izquierda: str = ""  # texto pegado al margen izquierdo (vacío = nada)
    derecha: str = ""  # texto pegado al margen derecho
    posicion: PosicionTexto = PosicionTexto.CENTRO  # altura de la línea de texto
    tamano: float = 0.052  # tamaño de letra relativo al lado más corto del video
    margen: float = 0.077  # distancia a los bordes, relativa al lado más corto
    fuente: Fuente = Fuente.INTER
    peso: int = 400  # 100 a 900
    color: RGB = (255, 255, 255)
    sombra: bool = False


@dataclass
class Configuracion:
    # La primera foto es la que arranca en pantalla completa (la más "adentro");
    # la última es la que termina ocupando el cuadro al final del video.
    fotos: list[Path]
    ancho: int = 1440
    alto: int = 1080
    fps: int = 30

    duracion_transicion: float = 1.07  # segundos que tarda una foto en pasar a ser recuadro
    pausa_inicial: float = 0.63
    pausa_final: float = 1.2
    pausa_por_foto: float = 0.0  # pausa entre transiciones
    suavizado: Suavizado = Suavizado.SUAVE
    pasos_por_segundo: float | None = 9.2  # efecto cuadro a cuadro; None = movimiento fluido

    escala_recuadro: float = 0.29  # tamaño del recuadro respecto de la foto que lo contiene
    margen: float = 0.015  # distancia mínima del recuadro al borde de la foto
    borde: float = 0.0  # grosor del marco, relativo al ancho del recuadro (0 = sin marco)
    color_borde: RGB = (255, 255, 255)
    semilla: int = 0  # misma semilla = mismas posiciones de los recuadros
    evitar_caras: bool = False  # detecta caras y ubica los recuadros donde no las tapen
    # Posiciones elegidas a mano: índice i del recuadro (foto i dentro de la i + 1) ->
    # esquina superior izquierda normalizada (x, y).
    posiciones_fijas: dict[int, tuple[float, float]] = field(default_factory=dict)

    calidad_fuente: float = 2.0  # resolución máxima de cada foto en memoria, en veces el ancho del video
    texto: ConfigTexto = field(default_factory=ConfigTexto)

    def validar(self) -> None:
        if not self.fotos:
            raise ValueError("Hace falta al menos una foto.")
        faltantes = [str(f) for f in self.fotos if not Path(f).is_file()]
        if faltantes:
            raise FileNotFoundError(f"No se encontraron: {', '.join(faltantes)}")
        if self.ancho % 2 or self.alto % 2:
            raise ValueError("El ancho y el alto tienen que ser pares (requisito de H.264).")
        if not 0.05 <= self.escala_recuadro <= 0.8:
            raise ValueError("escala_recuadro tiene que estar entre 0.05 y 0.8.")
        if self.escala_recuadro + 2 * self.margen > 1:
            raise ValueError("El recuadro con sus márgenes no entra en la foto.")
        if self.fps <= 0 or self.duracion_transicion <= 0:
            raise ValueError("fps y duracion_transicion tienen que ser positivos.")
        if self.pasos_por_segundo is not None and self.pasos_por_segundo <= 0:
            raise ValueError("pasos_por_segundo tiene que ser positivo.")

    def con_resolucion(self, ancho: int, alto: int, fps: int | None = None) -> Configuracion:
        """Copia con otra resolución (por ejemplo, para la vista previa)."""
        return dataclasses.replace(
            self, ancho=ancho - ancho % 2, alto=alto - alto % 2, fps=fps or self.fps
        )
