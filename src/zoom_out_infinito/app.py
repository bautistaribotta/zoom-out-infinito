"""Punto de entrada: abre la ventana de pywebview con la interfaz en React."""

from __future__ import annotations

import base64
import io
import os
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import webview
from PIL import Image, ImageOps

from zoom_out_infinito import __version__
from zoom_out_infinito.ajustes import configuracion_desde_ajustes, para_vista_previa
from zoom_out_infinito.motor import ExportacionCancelada, Renderizador, exportar
from zoom_out_infinito.motor.caras import detector
from zoom_out_infinito.motor.imagenes import CacheFotos, cargar_foto
from zoom_out_infinito.motor.posiciones import calcular_posiciones

DEV_SERVER_URL = "http://localhost:5173"
TIPOS_IMAGEN = ("Imágenes (*.jpg;*.jpeg;*.png;*.webp;*.bmp)",)
TIPOS_VIDEO = ("Video MP4 (*.mp4)",)
LADO_MINIATURA = 320
LADO_EDITOR = 1280  # foto de fondo del editor de recuadros
LADO_EDITOR_INTERIOR = 480
ICONO = Path(__file__).resolve().parent / "recursos" / "icono.ico"


def ruta_frontend() -> Path:
    """Devuelve la ruta al build de React, tanto en desarrollo como empaquetado."""
    if getattr(sys, "frozen", False):
        base = Path(getattr(sys, "_MEIPASS"))
    else:
        base = Path(__file__).resolve().parents[2]
    return base / "frontend" / "dist" / "index.html"


def _miniatura(ruta: str) -> dict[str, Any]:
    with Image.open(ruta) as im:
        im.draft("RGB", (LADO_MINIATURA, LADO_MINIATURA))
        im = ImageOps.exif_transpose(im).convert("RGB")
        im.thumbnail((LADO_MINIATURA, LADO_MINIATURA), Image.Resampling.LANCZOS)
    try:
        caras = len(detector().caras(Path(ruta)).caras)
    except Exception:
        caras = None  # la detección es opcional: si falla, la foto se usa igual
    return {"ruta": ruta, "nombre": Path(ruta).name, "miniatura": _data_url(im), "caras": caras}


def _data_url(im: Image.Image, calidad: int = 82) -> str:
    buffer = io.BytesIO()
    im.save(buffer, "JPEG", quality=calidad)
    return "data:image/jpeg;base64," + base64.b64encode(buffer.getvalue()).decode()


def _recorte(ruta: Path, ancho: int, alto: int, lado: int) -> str:
    """La foto recortada al formato del video, como data URL."""
    max_ancho = lado if ancho >= alto else round(lado * ancho / alto)
    bgr = cargar_foto(ruta, ancho, alto, max_ancho)
    return _data_url(Image.fromarray(bgr[..., ::-1]), calidad=85)


class Api:
    """Métodos expuestos a JavaScript vía window.pywebview.api.

    Todo lo que empieza con guion bajo queda oculto para JavaScript.
    """

    def __init__(self) -> None:
        self._ventana: webview.Window | None = None
        self._temporal = tempfile.TemporaryDirectory(prefix="zoom-out-infinito-")
        self._cache_previa = CacheFotos(capacidad=60)
        self._lock_previa = threading.Lock()
        self._render_previa = threading.Lock()
        self._cancelar_previa: threading.Event | None = None
        self._lock_export = threading.Lock()
        self._cancelar_export: threading.Event | None = None
        self._estado_export: dict[str, Any] = {"estado": "inactivo"}

    def _vincular(self, ventana: webview.Window) -> None:
        self._ventana = ventana

    # Información general -------------------------------------------------

    def version(self) -> str:
        return __version__

    # Fotos ---------------------------------------------------------------

    def elegir_fotos(self) -> list[dict[str, Any]]:
        if self._ventana is None:
            return []
        rutas = self._ventana.create_file_dialog(
            webview.FileDialog.OPEN, allow_multiple=True, file_types=TIPOS_IMAGEN
        )
        if not rutas:
            return []
        with ThreadPoolExecutor() as pool:
            resultados = list(pool.map(self._miniatura_segura, rutas))
        return [r for r in resultados if r is not None]

    @staticmethod
    def _miniatura_segura(ruta: str) -> dict[str, Any] | None:
        try:
            return _miniatura(ruta)
        except Exception:
            return None  # archivo dañado o formato no soportado

    # Editor de recuadros ------------------------------------------------

    def editor_recuadro(self, ajustes: dict[str, Any], indice: int) -> dict[str, Any]:
        """Datos para acomodar a mano el recuadro que va dentro de la foto `indice`
        (es decir, la foto indice - 1 achicada): las dos fotos recortadas al formato,
        la posición actual (automática o fija) y las caras detectadas."""
        try:
            cfg = configuracion_desde_ajustes(ajustes)
            cfg.validar()
            if not 1 <= indice < len(cfg.fotos):
                return {"error": "Esa foto no contiene ningún recuadro."}
            posiciones = calcular_posiciones(cfg)
            caras = detector().caras(cfg.fotos[indice]).en_recorte(cfg.ancho, cfg.alto)
            return {
                "fondo": _recorte(cfg.fotos[indice], cfg.ancho, cfg.alto, LADO_EDITOR),
                "interior": _recorte(cfg.fotos[indice - 1], cfg.ancho, cfg.alto, LADO_EDITOR_INTERIOR),
                "posicion": list(posiciones[indice - 1]),
                "escala": cfg.escala_recuadro,
                "margen": cfg.margen,
                "caras": [list(c) for c in caras],
            }
        except Exception as exc:
            return {"error": str(exc)}

    # Vista previa --------------------------------------------------------

    def previsualizar(self, ajustes: dict[str, Any]) -> dict[str, Any] | None:
        """Genera un MP4 chico y lo devuelve en base64. Si llega un pedido nuevo mientras
        se genera, el anterior se cancela y devuelve None."""
        cancelar = threading.Event()
        with self._lock_previa:
            if self._cancelar_previa is not None:
                self._cancelar_previa.set()
            self._cancelar_previa = cancelar

        with self._render_previa:
            if cancelar.is_set():
                return None
            try:
                cfg = para_vista_previa(configuracion_desde_ajustes(ajustes))
                salida = Path(self._temporal.name) / "previa.mp4"
                exportar(cfg, salida, cancelar=cancelar, crf=26, preset="ultrafast",
                         cache=self._cache_previa)
            except ExportacionCancelada:
                return None
            except Exception as exc:
                return {"error": str(exc)}
            datos = base64.b64encode(salida.read_bytes()).decode()
            return {"video": datos, "duracion": Renderizador(cfg, self._cache_previa).duracion}

    # Exportación ---------------------------------------------------------

    def exportar(self, ajustes: dict[str, Any]) -> dict[str, Any]:
        if self._ventana is None:
            return {"iniciado": False}
        with self._lock_export:
            if self._estado_export["estado"] == "exportando":
                return {"iniciado": False, "error": "Ya hay una exportación en curso."}
        try:
            cfg = configuracion_desde_ajustes(ajustes)
            cfg.validar()
        except Exception as exc:
            return {"iniciado": False, "error": str(exc)}

        eleccion = self._ventana.create_file_dialog(
            webview.FileDialog.SAVE, save_filename="zoom-out-infinito.mp4", file_types=TIPOS_VIDEO
        )
        if not eleccion:
            return {"iniciado": False}
        ruta = Path(eleccion[0] if isinstance(eleccion, (list, tuple)) else eleccion)
        if ruta.suffix.lower() != ".mp4":
            ruta = ruta.with_suffix(".mp4")

        cancelar = threading.Event()
        with self._lock_export:
            self._cancelar_export = cancelar
            self._estado_export = {"estado": "exportando", "hecho": 0, "total": 0, "ruta": str(ruta)}

        threading.Thread(target=self._exportar, args=(cfg, ruta, cancelar), daemon=True).start()
        return {"iniciado": True, "ruta": str(ruta)}

    def _exportar(self, cfg, ruta: Path, cancelar: threading.Event) -> None:
        def progreso(hecho: int, total: int) -> None:
            with self._lock_export:
                self._estado_export.update(hecho=hecho, total=total)

        try:
            exportar(cfg, ruta, progreso=progreso, cancelar=cancelar)
            nuevo = {"estado": "listo"}
        except ExportacionCancelada:
            nuevo = {"estado": "cancelado"}
        except Exception as exc:
            nuevo = {"estado": "error", "error": str(exc)}
        with self._lock_export:
            self._estado_export.update(nuevo)

    def estado_exportacion(self) -> dict[str, Any]:
        with self._lock_export:
            return dict(self._estado_export)

    def cancelar_exportacion(self) -> None:
        with self._lock_export:
            if self._cancelar_export is not None:
                self._cancelar_export.set()

    def mostrar_en_carpeta(self, ruta: str) -> None:
        if sys.platform == "win32" and Path(ruta).exists():
            subprocess.Popen(["explorer", "/select,", str(Path(ruta))])


def main() -> None:
    modo_dev = os.environ.get("ZOI_DEV") == "1"
    url = DEV_SERVER_URL if modo_dev else str(ruta_frontend())

    api = Api()
    ventana = webview.create_window(
        "Zoom Out Infinito",
        url,
        js_api=api,
        width=1280,
        height=720,
        min_size=(1000, 620),
        maximized=True,
        # pywebview solo acepta hexadecimal acá; equivale a oklch(0.145 0 0),
        # el --background oscuro de shadcn. Evita el destello blanco al abrir.
        background_color="#0A0A0A",
    )
    api._vincular(ventana)
    webview.start(debug=modo_dev, icon=str(ICONO))


if __name__ == "__main__":
    main()
