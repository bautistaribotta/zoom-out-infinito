"""Conversión de colores oklch (los que usa la interfaz) a RGB de 8 bits (los que usa el motor)."""

from __future__ import annotations

import math
import re

from .config import RGB

_PATRON = re.compile(
    r"^\s*oklch\(\s*([\d.]+)(%?)\s+([\d.]+)\s+([\d.]+)(?:deg)?\s*(?:/\s*[\d.]+%?\s*)?\)\s*$",
    re.IGNORECASE,
)


def _gamma(x: float) -> int:
    x = 12.92 * x if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055
    return round(min(1.0, max(0.0, x)) * 255)


def oklch_a_rgb(texto: str) -> RGB:
    """Convierte 'oklch(L C H)' a (r, g, b). L puede ir en 0..1 o en porcentaje.
    Los colores fuera de la gama sRGB se recortan."""
    coincidencia = _PATRON.match(texto)
    if not coincidencia:
        raise ValueError(f"Color oklch inválido: {texto!r}")
    l_txt, porcentaje, c_txt, h_txt = coincidencia.groups()
    L = float(l_txt) / (100 if porcentaje else 1)
    C, h = float(c_txt), math.radians(float(h_txt))
    a, b = C * math.cos(h), C * math.sin(h)

    l_ = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m_ = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s_ = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3

    r = 4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_
    g = -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_
    bl = -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_
    return _gamma(r), _gamma(g), _gamma(bl)
