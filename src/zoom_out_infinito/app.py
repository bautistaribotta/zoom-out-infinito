"""Punto de entrada: abre la ventana de pywebview con la interfaz en React."""

import os
import sys
from pathlib import Path

import webview

from zoom_out_infinito import __version__

DEV_SERVER_URL = "http://localhost:5173"
EXTENSIONES_IMAGEN = ("Imágenes (*.jpg;*.jpeg;*.png;*.webp;*.bmp)",)


def ruta_frontend() -> Path:
    """Devuelve la ruta al build de React, tanto en desarrollo como empaquetado."""
    if getattr(sys, "frozen", False):
        base = Path(getattr(sys, "_MEIPASS"))
    else:
        base = Path(__file__).resolve().parents[2]
    return base / "frontend" / "dist" / "index.html"


class Api:
    """Métodos expuestos a JavaScript vía window.pywebview.api."""

    def __init__(self) -> None:
        self._ventana: webview.Window | None = None

    def vincular(self, ventana: webview.Window) -> None:
        self._ventana = ventana

    def version(self) -> str:
        return __version__

    def elegir_fotos(self) -> list[str]:
        if self._ventana is None:
            return []
        rutas = self._ventana.create_file_dialog(
            webview.FileDialog.OPEN,
            allow_multiple=True,
            file_types=EXTENSIONES_IMAGEN,
        )
        return list(rutas or [])


def main() -> None:
    modo_dev = os.environ.get("ZOI_DEV") == "1"
    url = DEV_SERVER_URL if modo_dev else str(ruta_frontend())

    api = Api()
    ventana = webview.create_window(
        "Zoom Out Infinito",
        url,
        js_api=api,
        width=1280,
        height=800,
        min_size=(960, 600),
        # pywebview solo acepta hexadecimal acá; equivale a oklch(0.145 0 0),
        # el --background oscuro de shadcn. Evita el destello blanco al abrir.
        background_color="#0A0A0A",
    )
    api.vincular(ventana)
    webview.start(debug=modo_dev)


if __name__ == "__main__":
    main()
