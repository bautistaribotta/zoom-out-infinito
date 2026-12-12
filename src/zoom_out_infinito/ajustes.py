"""Traducción de los ajustes que manda la interfaz (JSON) a la configuración del motor."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from zoom_out_infinito.motor import ConfigTexto, Configuracion, PosicionTexto, Suavizado
from zoom_out_infinito.motor.colores import oklch_a_rgb
from zoom_out_infinito.motor.config import Fuente

FORMATOS: dict[str, tuple[int, int]] = {
    "vertical": (1080, 1920),
    "cuadrado": (1080, 1080),
    "horizontal": (1440, 1080),  # 4:3, como el video de ejemplo
    "panoramico": (1920, 1080),
}
PASOS_POR_SEGUNDO = 9.2  # efecto cuadro a cuadro medido en el video de ejemplo
LADO_VISTA_PREVIA = 640
FPS_VISTA_PREVIA = 30  # igual que el video final, para que el cuadro a cuadro se vea igual


def configuracion_desde_ajustes(ajustes: dict[str, Any]) -> Configuracion:
    ancho, alto = FORMATOS[ajustes.get("formato", "horizontal")]
    texto = ajustes.get("texto") or {}
    return Configuracion(
        fotos=[Path(r) for r in ajustes.get("fotos", [])],
        ancho=ancho,
        alto=alto,
        duracion_transicion=float(ajustes.get("duracion", 1.07)),
        suavizado=Suavizado(ajustes.get("suavizado", "suave")),
        pasos_por_segundo=PASOS_POR_SEGUNDO if ajustes.get("cuadroACuadro", True) else None,
        escala_recuadro=float(ajustes.get("escala", 0.29)),
        borde=float(ajustes.get("grosorMarco", 0.015)) if ajustes.get("marco", False) else 0.0,
        color_borde=oklch_a_rgb(ajustes.get("colorMarco", "oklch(1 0 0)")),
        semilla=int(ajustes.get("semilla", 0)),
        evitar_caras=bool(ajustes.get("evitarCaras", True)),
        posiciones_fijas=_posiciones_fijas(ajustes.get("recuadros") or []),
        texto=ConfigTexto(
            izquierda=str(texto.get("izquierda", "")),
            derecha=str(texto.get("derecha", "")),
            posicion=PosicionTexto(texto.get("posicion", "centro")),
            tamano=float(texto.get("tamano", 0.052)),
            fuente=Fuente(texto.get("fuente", "inter")),
            color=oklch_a_rgb(texto.get("color", "oklch(1 0 0)")),
        ),
    )


def _posiciones_fijas(recuadros: list[Any]) -> dict[int, tuple[float, float]]:
    """`recuadros[j]` es la posición elegida a mano del recuadro que va dentro de la foto j
    (o null). En el motor eso es el recuadro j - 1: la foto j - 1 dentro de la j."""
    fijas = {}
    for j, r in enumerate(recuadros):
        if j >= 1 and r is not None:
            fijas[j - 1] = (float(r[0]), float(r[1]))
    return fijas


def para_vista_previa(cfg: Configuracion) -> Configuracion:
    """Misma configuración a baja resolución, para generar la vista previa rápido."""
    factor = LADO_VISTA_PREVIA / max(cfg.ancho, cfg.alto)
    previa = cfg.con_resolucion(round(cfg.ancho * factor), round(cfg.alto * factor),
                                fps=FPS_VISTA_PREVIA)
    previa.calidad_fuente = 1.5
    return previa
