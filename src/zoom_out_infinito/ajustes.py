"""Traducción de los ajustes que manda la interfaz (JSON) a la configuración del motor."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from zoom_out_infinito.motor import ConfigTexto, Configuracion, PosicionTexto, Suavizado
from zoom_out_infinito.motor.colores import oklch_a_rgb

FORMATOS: dict[str, tuple[int, int]] = {
    "vertical": (1080, 1920),
    "cuadrado": (1080, 1080),
    "horizontal": (1920, 1080),
}
LADO_VISTA_PREVIA = 640
FPS_VISTA_PREVIA = 24


def configuracion_desde_ajustes(ajustes: dict[str, Any]) -> Configuracion:
    ancho, alto = FORMATOS[ajustes.get("formato", "vertical")]
    texto = ajustes.get("texto") or {}
    return Configuracion(
        fotos=[Path(r) for r in ajustes.get("fotos", [])],
        ancho=ancho,
        alto=alto,
        fps=int(ajustes.get("fps", 30)),
        duracion_transicion=float(ajustes.get("duracion", 1.8)),
        suavizado=Suavizado(ajustes.get("suavizado", "continuo")),
        escala_recuadro=float(ajustes.get("escala", 0.32)),
        borde=float(ajustes.get("grosorMarco", 0.015)) if ajustes.get("marco", True) else 0.0,
        color_borde=oklch_a_rgb(ajustes.get("colorMarco", "oklch(1 0 0)")),
        semilla=int(ajustes.get("semilla", 0)),
        texto=ConfigTexto(
            contenido=str(texto.get("contenido", "")),
            posicion=PosicionTexto(texto.get("posicion", "centro")),
            tamano=float(texto.get("tamano", 0.1)),
            color=oklch_a_rgb(texto.get("color", "oklch(1 0 0)")),
        ),
    )


def para_vista_previa(cfg: Configuracion) -> Configuracion:
    """Misma configuración a baja resolución, para generar la vista previa rápido."""
    factor = LADO_VISTA_PREVIA / max(cfg.ancho, cfg.alto)
    previa = cfg.con_resolucion(round(cfg.ancho * factor), round(cfg.alto * factor),
                                fps=FPS_VISTA_PREVIA)
    previa.calidad_fuente = 1.5
    return previa
