"""Configuración de un render."""

from __future__ import annotations

import dataclasses
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path

RGB = tuple[int, int, int]


class Suavizado(str, Enum):
    CONTINUO = "continuo"  # velocidad de zoom constante durante todo el video
    SUAVE = "suave"  # la cámara frena en cada foto (ease in-out por transición)


class PosicionTexto(str, Enum):
    ARRIBA = "arriba"
    CENTRO = "centro"
    ABAJO = "abajo"


@dataclass
class ConfigTexto:
    contenido: str = ""  # vacío = sin texto; los saltos de línea separan renglones
    posicion: PosicionTexto = PosicionTexto.CENTRO
    tamano: float = 0.1  # alto de letra relativo al lado más corto del video
    peso: int = 700  # 100 a 900 (Geist variable)
    color: RGB = (255, 255, 255)
    sombra: bool = True


@dataclass
class Configuracion:
    # La primera foto es la que arranca en pantalla completa (la más "adentro");
    # la última es la que termina ocupando el cuadro al final del video.
    fotos: list[Path]
    ancho: int = 1080
    alto: int = 1920
    fps: int = 30

    duracion_transicion: float = 1.8  # segundos que tarda una foto en pasar a ser recuadro
    pausa_inicial: float = 0.5
    pausa_final: float = 1.5
    pausa_por_foto: float = 0.0  # pausa entre transiciones
    suavizado: Suavizado = Suavizado.CONTINUO

    escala_recuadro: float = 0.32  # tamaño del recuadro respecto de la foto que lo contiene
    margen: float = 0.06  # distancia mínima del recuadro al borde de la foto
    borde: float = 0.015  # grosor del marco, relativo al ancho del recuadro (0 = sin marco)
    color_borde: RGB = (255, 255, 255)
    semilla: int = 0  # misma semilla = mismas posiciones de los recuadros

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

    def con_resolucion(self, ancho: int, alto: int, fps: int | None = None) -> Configuracion:
        """Copia con otra resolución (por ejemplo, para la vista previa)."""
        return dataclasses.replace(
            self, ancho=ancho - ancho % 2, alto=alto - alto % 2, fps=fps or self.fps
        )
