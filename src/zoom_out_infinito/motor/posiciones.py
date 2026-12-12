"""Ubicación de cada recuadro dentro de la foto siguiente."""

from __future__ import annotations

import random
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .config import Configuracion

# Anclas en una grilla de 3x3: (columna, fila), con 0 = izquierda/arriba y 2 = derecha/abajo.
ANCLAS = [(col, fila) for fila in range(3) for col in range(3)]
CENTRO = (1, 1)
PESO_CENTRO = 0.8  # en el video de ejemplo el centro aparece seguido
JITTER = 0.04  # variación aleatoria alrededor del ancla, en fracción de la holgura


def generar_posiciones(
    cantidad: int, escala: float, margen: float, semilla: int = 0
) -> list[tuple[float, float]]:
    """Devuelve `cantidad` esquinas superiores izquierdas normalizadas (x, y en 0..1).

    La posición i indica dónde va la foto i, achicada a `escala`, dentro de la foto i + 1.
    Nunca repite el ancla anterior, así el recuadro se mueve por toda la pantalla.
    """
    rng = random.Random(semilla)
    holgura = 1.0 - escala - 2 * margen
    posiciones: list[tuple[float, float]] = []
    anterior: tuple[int, int] | None = None

    for _ in range(cantidad):
        opciones = [a for a in ANCLAS if a != anterior]
        pesos = [PESO_CENTRO if a == CENTRO else 1.0 for a in opciones]
        col, fila = rng.choices(opciones, weights=pesos)[0]
        fx = min(1.0, max(0.0, col / 2 + rng.uniform(-JITTER, JITTER)))
        fy = min(1.0, max(0.0, fila / 2 + rng.uniform(-JITTER, JITTER)))
        posiciones.append((margen + fx * holgura, margen + fy * holgura))
        anterior = (col, fila)

    return posiciones


# --- Posiciones que esquivan caras -------------------------------------------------

DIVISIONES = 8  # candidatos por eje: 0, 1/8, ..., 1 de la holgura (81 en total)
PESO_CARA = 10.0  # costo de tapar una cara entera
PESO_ULTIMO = 3.0  # el último recuadro queda quieto al final del video: pesa más
PENALIDAD_REPETIR = 4.0  # repetir el ancla anterior (solo pasa si no queda otra)
PESO_DESVIO = 0.3  # preferencia por las 9 anclas exactas, como en el video de ejemplo
AZAR = 0.25  # ruido por ancla para que la semilla siga cambiando las posiciones

Rect = tuple[float, float, float, float]


def _tapado(x: float, y: float, escala: float, caras: list[Rect]) -> float:
    """Cuánto tapa el recuadro: suma de la fracción de cada cara que queda debajo.
    Las caras chicas (gente de fondo) cuentan menos."""
    total = 0.0
    for x0, y0, x1, y1 in caras:
        ix = min(x + escala, x1) - max(x, x0)
        iy = min(y + escala, y1) - max(y, y0)
        if ix > 0 and iy > 0:
            area = (x1 - x0) * (y1 - y0)
            importancia = 0.5 + 0.5 * min(1.0, (y1 - y0) / 0.2)
            total += importancia * ix * iy / max(area, 1e-9)
    return total


def elegir_posiciones(
    cantidad: int,
    escala: float,
    margen: float,
    semilla: int = 0,
    caras: list[list[Rect]] | None = None,
    fijas: dict[int, tuple[float, float]] | None = None,
) -> list[tuple[float, float]]:
    """Como `generar_posiciones`, pero eligiendo para cada recuadro el lugar que menos
    caras tapa en la foto que lo contiene.

    `caras[i]` son las caras de la foto i + 1 (la que contiene al recuadro i), en
    coordenadas normalizadas del recorte. `fijas` fija a mano la posición de algunos
    recuadros (esquina superior izquierda normalizada); el resto se acomoda alrededor.

    Se resuelve exacto con programación dinámica sobre los candidatos, así se evita
    repetir el ancla anterior sin resignar caras.
    """
    if cantidad <= 0:
        return []
    caras = caras or [[] for _ in range(cantidad)]
    fijas = fijas or {}
    rng = random.Random(semilla)
    holgura = 1.0 - escala - 2 * margen
    pasos = [k / DIVISIONES for k in range(DIVISIONES + 1)]

    # Candidatos de cada recuadro: (x, y, ancla, costo propio)
    etapas: list[list[tuple[float, float, tuple[int, int], float]]] = []
    for i in range(cantidad):
        peso = PESO_CARA * (PESO_ULTIMO if i == cantidad - 1 else 1.0)
        # Se sortea siempre, aunque el recuadro esté fijo, así fijar uno no cambia los demás
        ruido = {a: rng.uniform(0, AZAR) * (1 / PESO_CENTRO if a == CENTRO else 1.0)
                 for a in ANCLAS}
        if i in fijas:
            x, y = fijas[i]
            x = min(max(x, margen), margen + holgura)
            y = min(max(y, margen), margen + holgura)
            fx = (x - margen) / holgura if holgura > 0 else 0.5
            fy = (y - margen) / holgura if holgura > 0 else 0.5
            etapas.append([(x, y, (round(fx * 2), round(fy * 2)), 0.0)])
            continue
        candidatos = []
        for fy in pasos:
            for fx in pasos:
                ancla = (round(fx * 2), round(fy * 2))
                desvio = abs(fx - ancla[0] / 2) + abs(fy - ancla[1] / 2)
                x, y = margen + fx * holgura, margen + fy * holgura
                costo = peso * _tapado(x, y, escala, caras[i]) + PESO_DESVIO * desvio + ruido[ancla]
                candidatos.append((x, y, ancla, costo))
        etapas.append(candidatos)

    # Programación dinámica: mejor[i][j] = costo mínimo hasta el candidato j del recuadro i
    mejor = [[c[3] for c in etapas[0]]]
    previo: list[list[int]] = [[-1] * len(etapas[0])]
    for i in range(1, cantidad):
        fila, origen = [], []
        for c in etapas[i]:
            opciones = (
                mejor[i - 1][k] + (PENALIDAD_REPETIR if p[2] == c[2] else 0.0)
                for k, p in enumerate(etapas[i - 1])
            )
            k_min, costo_min = min(enumerate(opciones), key=lambda t: t[1])
            fila.append(costo_min + c[3])
            origen.append(k_min)
        mejor.append(fila)
        previo.append(origen)

    j = min(range(len(mejor[-1])), key=mejor[-1].__getitem__)
    elegidas = []
    for i in range(cantidad - 1, -1, -1):
        elegidas.append(etapas[i][j][:2])
        j = previo[i][j]
    elegidas.reverse()
    return elegidas


def calcular_posiciones(cfg: Configuracion) -> list[tuple[float, float]]:
    """Posiciones de todos los recuadros de un render según la configuración."""
    cantidad = len(cfg.fotos) - 1
    if cantidad <= 0:
        return []
    fijas = {i: p for i, p in cfg.posiciones_fijas.items() if 0 <= i < cantidad}
    if not cfg.evitar_caras:
        posiciones = generar_posiciones(cantidad, cfg.escala_recuadro, cfg.margen, cfg.semilla)
        holgura = 1.0 - cfg.escala_recuadro - cfg.margen
        for i, (x, y) in fijas.items():
            posiciones[i] = (min(max(x, cfg.margen), holgura), min(max(y, cfg.margen), holgura))
        return posiciones
    from .caras import detector

    d = detector()
    caras = [d.caras(f).en_recorte(cfg.ancho, cfg.alto) for f in cfg.fotos[1:]]
    return elegir_posiciones(cantidad, cfg.escala_recuadro, cfg.margen, cfg.semilla, caras, fijas)
