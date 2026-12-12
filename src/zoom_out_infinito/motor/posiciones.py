"""Ubicación de cada recuadro dentro de la foto siguiente."""

from __future__ import annotations

import random

# Anclas en una grilla de 3x3: (columna, fila), con 0 = izquierda/arriba y 2 = derecha/abajo.
ANCLAS = [(col, fila) for fila in range(3) for col in range(3)]
CENTRO = (1, 1)
JITTER = 0.12  # variación aleatoria alrededor del ancla, en fracción de la holgura


def generar_posiciones(
    cantidad: int, escala: float, margen: float, semilla: int = 0
) -> list[tuple[float, float]]:
    """Devuelve `cantidad` esquinas superiores izquierdas normalizadas (x, y en 0..1).

    La posición i indica dónde va la foto i, achicada a `escala`, dentro de la foto i + 1.
    Nunca repite el ancla anterior, y el centro sale con menos frecuencia para que el
    recuadro se mueva por toda la pantalla.
    """
    rng = random.Random(semilla)
    holgura = 1.0 - escala - 2 * margen
    posiciones: list[tuple[float, float]] = []
    anterior: tuple[int, int] | None = None

    for _ in range(cantidad):
        opciones = [a for a in ANCLAS if a != anterior]
        pesos = [0.4 if a == CENTRO else 1.0 for a in opciones]
        col, fila = rng.choices(opciones, weights=pesos)[0]
        fx = min(1.0, max(0.0, col / 2 + rng.uniform(-JITTER, JITTER)))
        fy = min(1.0, max(0.0, fila / 2 + rng.uniform(-JITTER, JITTER)))
        posiciones.append((margen + fx * holgura, margen + fy * holgura))
        anterior = (col, fila)

    return posiciones
