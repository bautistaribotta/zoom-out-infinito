"""Uso por línea de comandos, para probar el motor sin la interfaz.

    python -m zoom_out_infinito.motor carpeta_o_fotos... -o salida.mp4 [opciones]
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

from .config import ConfigTexto, Configuracion, PosicionTexto, Suavizado
from .exportar import exportar

EXTENSIONES = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def _resolver_fotos(entradas: list[str]) -> list[Path]:
    fotos: list[Path] = []
    for entrada in entradas:
        ruta = Path(entrada)
        if ruta.is_dir():
            fotos += sorted(p for p in ruta.iterdir() if p.suffix.lower() in EXTENSIONES)
        else:
            fotos.append(ruta)
    return fotos


def _resolucion(texto: str) -> tuple[int, int]:
    ancho, alto = texto.lower().split("x")
    return int(ancho), int(alto)


def main() -> None:
    p = argparse.ArgumentParser(prog="zoom_out_infinito.motor", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("fotos", nargs="+", help="fotos o carpetas, en orden (la primera arranca en pantalla)")
    p.add_argument("-o", "--salida", type=Path, default=Path("zoom_out.mp4"))
    p.add_argument("--resolucion", type=_resolucion, default=(1440, 1080), help="ANCHOxALTO")
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--duracion", type=float, default=1.07, help="segundos por transición")
    p.add_argument("--escala", type=float, default=0.29, help="tamaño del recuadro (0.05 a 0.8)")
    p.add_argument("--borde", type=float, default=0.0)
    p.add_argument("--semilla", type=int, default=0)
    p.add_argument("--evitar-caras", action="store_true", help="ubica los recuadros sin tapar caras")
    p.add_argument("--continuo", action="store_true", help="velocidad constante, sin frenar")
    p.add_argument("--fluido", action="store_true", help="sin efecto cuadro a cuadro")
    p.add_argument("--texto-izquierda", default="", help='por ejemplo "my 2026"')
    p.add_argument("--texto-derecha", default="", help='por ejemplo "in pictures"')
    p.add_argument("--posicion-texto", choices=[x.value for x in PosicionTexto], default="centro")
    args = p.parse_args()

    ancho, alto = args.resolucion
    cfg = Configuracion(
        fotos=_resolver_fotos(args.fotos),
        ancho=ancho,
        alto=alto,
        fps=args.fps,
        duracion_transicion=args.duracion,
        escala_recuadro=args.escala,
        borde=args.borde,
        semilla=args.semilla,
        evitar_caras=args.evitar_caras,
        suavizado=Suavizado.CONTINUO if args.continuo else Suavizado.SUAVE,
        pasos_por_segundo=None if args.fluido else 9.2,
        texto=ConfigTexto(
            izquierda=args.texto_izquierda,
            derecha=args.texto_derecha,
            posicion=PosicionTexto(args.posicion_texto),
        ),
    )

    inicio = time.perf_counter()

    def progreso(hecho: int, total: int) -> None:
        print(f"\rRenderizando {hecho}/{total} cuadros", end="", file=sys.stderr, flush=True)

    salida = exportar(cfg, args.salida, progreso=progreso)
    print(f"\nListo: {salida} ({time.perf_counter() - inicio:.1f} s)", file=sys.stderr)


if __name__ == "__main__":
    main()
