"""Exportación a MP4 enviando los cuadros crudos a ffmpeg por stdin."""

from __future__ import annotations

import subprocess
import sys
import threading
from collections.abc import Callable
from pathlib import Path

import imageio_ffmpeg

from .config import Configuracion
from .imagenes import CacheFotos
from .render import Renderizador

Progreso = Callable[[int, int], None]


class ExportacionCancelada(Exception):
    pass


def exportar(
    cfg: Configuracion,
    salida: Path,
    progreso: Progreso | None = None,
    cancelar: threading.Event | None = None,
    crf: int = 18,
    preset: str = "medium",
    cache: CacheFotos | None = None,
) -> Path:
    """Renderiza el video completo. Escribe a un archivo temporal y lo renombra al
    terminar, así nunca queda un MP4 a medias con el nombre final."""
    salida = Path(salida)
    temporal = salida.with_name(salida.stem + ".parcial.mp4")
    renderizador = Renderizador(cfg, cache)
    total = renderizador.total_cuadros

    comando = [
        imageio_ffmpeg.get_ffmpeg_exe(),
        "-y", "-loglevel", "error", "-nostats",
        "-f", "rawvideo", "-pix_fmt", "bgr24",
        "-s", f"{cfg.ancho}x{cfg.alto}", "-r", str(cfg.fps),
        "-i", "-",
        "-an",
        "-c:v", "libx264", "-preset", preset, "-crf", str(crf),
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        str(temporal),
    ]
    proceso = subprocess.Popen(
        comando,
        stdin=subprocess.PIPE,
        stderr=subprocess.PIPE,
        creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
    )
    assert proceso.stdin is not None and proceso.stderr is not None

    try:
        for k in range(total):
            if cancelar is not None and cancelar.is_set():
                raise ExportacionCancelada()
            proceso.stdin.write(renderizador.cuadro(k).tobytes())
            if progreso is not None:
                progreso(k + 1, total)
        proceso.stdin.close()
        error = proceso.stderr.read().decode(errors="replace")
        if proceso.wait() != 0:
            raise RuntimeError(f"ffmpeg falló: {error.strip()}")
    except BaseException as exc:
        proceso.kill()
        proceso.wait()
        temporal.unlink(missing_ok=True)
        if isinstance(exc, BrokenPipeError):
            error = proceso.stderr.read().decode(errors="replace")
            raise RuntimeError(f"ffmpeg se cerró inesperadamente: {error.strip()}") from exc
        raise

    temporal.replace(salida)
    return salida
